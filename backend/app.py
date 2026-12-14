from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from config import Config
from models import db, User, Book, Category, BorrowRecord
from auth import bcrypt, generate_token, token_required
from datetime import datetime, timedelta
from sqlalchemy import func
import io
from openpyxl import Workbook, load_workbook

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)
bcrypt.init_app(app)
db.init_app(app)


@app.before_request
def create_tables():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            password=bcrypt.generate_password_hash('123456').decode('utf-8'),
            real_name='管理员',
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()


# ---------- 认证 ----------
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'code': 400, 'message': '用户名已存在'}), 400
    hashed_pw = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    user = User(
        username=data['username'],
        password=hashed_pw,
        real_name=data.get('real_name', '')
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({'code': 200, 'message': '注册成功'})


@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()
    if user and user.status == 0:
        return jsonify({'code': 403, 'message': '账号已被禁用'}), 403
    if user and bcrypt.check_password_hash(user.password, data['password']):
        token = generate_token(user.id)
        return jsonify({
            'code': 200,
            'message': '登录成功',
            'data': {
                'token': token,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'real_name': user.real_name,
                    'role': user.role
                }
            }
        })
    return jsonify({'code': 401, 'message': '用户名或密码错误'}), 401


# ---------- 图书 ----------
@app.route('/api/books', methods=['GET'])
@token_required
def get_books(current_user):
    page = request.args.get('page', 1, type=int)
    size = request.args.get('size', 10, type=int)
    keyword = request.args.get('keyword', '')
    query = Book.query
    if keyword:
        query = query.filter(Book.title.contains(keyword) | Book.author.contains(keyword))
    pagination = query.paginate(page=page, per_page=size, error_out=False)
    books = []
    for b in pagination.items:
        books.append({
            'id': b.id,
            'title': b.title,
            'author': b.author,
            'isbn': b.isbn,
            'category': b.category.name if b.category else '未分类',
            'total_count': b.total_count,
            'available_count': b.available_count
        })
    return jsonify({
        'code': 200,
        'data': {
            'list': books,
            'total': pagination.total,
            'page': page,
            'size': size
        }
    })


@app.route('/api/books', methods=['POST'])
@token_required
def add_book(current_user):
    if current_user.role != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    data = request.get_json()
    cat_name = data.get('category', '未分类')
    category = Category.query.filter_by(name=cat_name).first()
    if not category:
        category = Category(name=cat_name)
        db.session.add(category)
        db.session.flush()
    book = Book(
        title=data['title'],
        author=data.get('author', ''),
        isbn=data.get('isbn'),
        category_id=category.id,
        total_count=data.get('total_count', 1),
        available_count=data.get('total_count', 1)
    )
    db.session.add(book)
    db.session.commit()
    return jsonify({'code': 200, 'message': '添加成功'})


@app.route('/api/books/<int:book_id>', methods=['PUT'])
@token_required
def update_book(current_user, book_id):
    if current_user.role != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    book = Book.query.get(book_id)
    if not book:
        return jsonify({'code': 404, 'message': '图书不存在'}), 404
    data = request.get_json()
    book.title = data.get('title', book.title)
    book.author = data.get('author', book.author)
    book.isbn = data.get('isbn', book.isbn)
    cat_name = data.get('category', None)
    if cat_name:
        category = Category.query.filter_by(name=cat_name).first()
        if not category:
            category = Category(name=cat_name)
            db.session.add(category)
            db.session.flush()
        book.category_id = category.id
    if 'total_count' in data:
        new_total = data['total_count']
        delta = new_total - book.total_count
        book.total_count = new_total
        book.available_count = max(0, book.available_count + delta)
        if book.available_count > book.total_count:
            book.available_count = book.total_count
    db.session.commit()
    return jsonify({'code': 200, 'message': '更新成功'})


@app.route('/api/books/<int:book_id>', methods=['DELETE'])
@token_required
def delete_book(current_user, book_id):
    if current_user.role != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    book = Book.query.get(book_id)
    if not book:
        return jsonify({'code': 404, 'message': '图书不存在'}), 404
    active = BorrowRecord.query.filter_by(book_id=book_id, status='borrowed').count()
    if active > 0:
        return jsonify({'code': 400, 'message': '该书还有借阅未归还，无法删除'}), 400
    db.session.delete(book)
    db.session.commit()
    return jsonify({'code': 200, 'message': '删除成功'})


# ---------- 借阅 ----------
@app.route('/api/borrow', methods=['POST'])
@token_required
def borrow_book(current_user):
    data = request.get_json()
    book = Book.query.get(data['book_id'])
    if not book:
        return jsonify({'code': 404, 'message': '图书不存在'}), 404
    if book.available_count <= 0:
        return jsonify({'code': 400, 'message': '该书已被借完'}), 400
    if BorrowRecord.query.filter_by(user_id=current_user.id, status='borrowed').count() >= current_user.max_borrow_count:
        return jsonify({'code': 400, 'message': '已达到最大借阅数量'}), 400
    due_date = datetime.utcnow() + timedelta(days=30)
    record = BorrowRecord(user_id=current_user.id, book_id=book.id, borrow_due_date=due_date)
    book.available_count -= 1
    db.session.add(record)
    db.session.commit()
    return jsonify({'code': 200, 'message': '借阅成功', 'due_date': due_date.strftime('%Y-%m-%d')})


@app.route('/api/return/<int:record_id>', methods=['PUT'])
@token_required
def return_book(current_user, record_id):
    record = BorrowRecord.query.get(record_id)
    if not record or record.status == 'returned':
        return jsonify({'code': 400, 'message': '无效的借阅记录'}), 400
    if record.user_id != current_user.id and current_user.role != 'admin':
        return jsonify({'code': 403, 'message': '无权操作'}), 403
    now = datetime.utcnow()
    record.status = 'returned'
    record.return_date = now
    record.book.available_count += 1
    if record.borrow_due_date and now > record.borrow_due_date:
        days = (now - record.borrow_due_date).days + 1
        record.fine = round(days * 0.5, 2)
    db.session.commit()
    return jsonify({'code': 200, 'message': '归还成功', 'fine': record.fine})


@app.route('/api/records', methods=['GET'])
@token_required
def get_records(current_user):
    query = BorrowRecord.query
    if current_user.role != 'admin':
        query = query.filter_by(user_id=current_user.id)
    records = query.order_by(BorrowRecord.borrow_date.desc()).all()
    result = []
    for r in records:
        result.append({
            'id': r.id,
            'user_name': r.user.real_name or r.user.username,
            'book_title': r.book.title,
            'borrow_date': r.borrow_date.strftime('%Y-%m-%d %H:%M'),
            'due_date': r.borrow_due_date.strftime('%Y-%m-%d') if r.borrow_due_date else '',
            'return_date': r.return_date.strftime('%Y-%m-%d %H:%M') if r.return_date else None,
            'fine': r.fine,
            'fine_paid': r.fine_paid,
            'status': r.status
        })
    return jsonify({'code': 200, 'data': result})


# ---------- 用户管理 ----------
@app.route('/api/users', methods=['GET'])
@token_required
def get_users(current_user):
    if current_user.role != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    users = User.query.all()
    result = []
    for u in users:
        result.append({
            'id': u.id,
            'username': u.username,
            'real_name': u.real_name,
            'phone': u.phone,
            'email': u.email,
            'role': u.role,
            'status': u.status,
            'max_borrow_count': u.max_borrow_count,
            'created_at': u.created_at.strftime('%Y-%m-%d %H:%M') if u.created_at else ''
        })
    return jsonify({'code': 200, 'data': result})


@app.route('/api/users/<int:user_id>', methods=['PUT'])
@token_required
def update_user(current_user, user_id):
    if current_user.role != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    user = User.query.get(user_id)
    if not user:
        return jsonify({'code': 404, 'message': '用户不存在'}), 404
    if user.id == current_user.id:
        return jsonify({'code': 400, 'message': '不能修改自己的信息'}), 400
    data = request.get_json()
    if 'real_name' in data: user.real_name = data['real_name']
    if 'phone' in data: user.phone = data['phone']
    if 'email' in data: user.email = data['email']
    if 'role' in data: user.role = data['role']
    if 'status' in data: user.status = data['status']
    if 'max_borrow_count' in data: user.max_borrow_count = data['max_borrow_count']
    db.session.commit()
    return jsonify({'code': 200, 'message': '用户信息更新成功'})


@app.route('/api/users/<int:user_id>', methods=['DELETE'])
@token_required
def delete_user(current_user, user_id):
    if current_user.role != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    user = User.query.get(user_id)
    if not user:
        return jsonify({'code': 404, 'message': '用户不存在'}), 404
    if user.id == current_user.id:
        return jsonify({'code': 400, 'message': '不能删除自己'}), 400
    if BorrowRecord.query.filter_by(user_id=user_id, status='borrowed').count() > 0:
        return jsonify({'code': 400, 'message': '该用户还有借阅未归还，无法删除'}), 400
    db.session.delete(user)
    db.session.commit()
    return jsonify({'code': 200, 'message': '删除成功'})


# ---------- 逾期管理 ----------
@app.route('/api/overdue', methods=['GET'])
@token_required
def get_overdue_records(current_user):
    if current_user.role != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    now = datetime.utcnow()
    overdue_list = BorrowRecord.query.filter(
        BorrowRecord.status == 'borrowed',
        BorrowRecord.borrow_due_date < now
    ).order_by(BorrowRecord.borrow_due_date).all()
    unpaid_fines = BorrowRecord.query.filter(
        BorrowRecord.status == 'returned',
        BorrowRecord.fine > 0,
        BorrowRecord.fine_paid == False
    ).all()
    result = {'overdue_borrowing': [], 'unpaid_fines': []}
    for r in overdue_list:
        result['overdue_borrowing'].append({
            'id': r.id,
            'user_name': r.user.real_name or r.user.username,
            'book_title': r.book.title,
            'borrow_date': r.borrow_date.strftime('%Y-%m-%d'),
            'due_date': r.borrow_due_date.strftime('%Y-%m-%d'),
            'overdue_days': (now - r.borrow_due_date).days
        })
    for r in unpaid_fines:
        result['unpaid_fines'].append({
            'id': r.id,
            'user_name': r.user.real_name or r.user.username,
            'book_title': r.book.title,
            'return_date': r.return_date.strftime('%Y-%m-%d'),
            'fine': r.fine,
            'paid': r.fine_paid
        })
    return jsonify({'code': 200, 'data': result})


@app.route('/api/fine/pay/<int:record_id>', methods=['PUT'])
@token_required
def pay_fine(current_user, record_id):
    if current_user.role != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    record = BorrowRecord.query.get(record_id)
    if not record:
        return jsonify({'code': 404, 'message': '记录不存在'}), 404
    if record.fine_paid:
        return jsonify({'code': 400, 'message': '罚金已缴纳'}), 400
    record.fine_paid = True
    db.session.commit()
    return jsonify({'code': 200, 'message': '罚金已标记为已缴纳'})


# ---------- Excel 导入导出 ----------
@app.route('/api/books/export', methods=['GET'])
@token_required
def export_books_excel(current_user):
    if current_user.role != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    books = Book.query.all()
    wb = Workbook()
    ws = wb.active
    ws.title = "图书列表"
    headers = ['ID', '书名', '作者', 'ISBN', '分类', '总册数', '可借册数']
    ws.append(headers)
    for b in books:
        ws.append([b.id, b.title, b.author, b.isbn,
                   b.category.name if b.category else '未分类',
                   b.total_count, b.available_count])
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return send_file(output,
                     mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                     as_attachment=True,
                     download_name='books.xlsx')


@app.route('/api/books/import', methods=['POST'])
@token_required
def import_books_excel(current_user):
    if current_user.role != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    if 'file' not in request.files:
        return jsonify({'code': 400, 'message': '请上传Excel文件'}), 400
    file = request.files['file']
    if not file.filename.endswith(('.xlsx', '.xls')):
        return jsonify({'code': 400, 'message': '仅支持 .xlsx 或 .xls 格式'}), 400
    try:
        wb = load_workbook(filename=io.BytesIO(file.read()))
        ws = wb.active
        rows = list(ws.iter_rows(min_row=2, values_only=True))
        success, errors = 0, []
        for idx, row in enumerate(rows, start=2):
            if not row or len(row) < 5:
                errors.append(f'第{idx}行数据不完整，已跳过')
                continue
            title, author, isbn, cat_name, total_count = row[0], row[1], row[2], row[3], row[4]
            if not title:
                errors.append(f'第{idx}行书名为空，已跳过')
                continue
            cat_name = cat_name or '未分类'
            category = Category.query.filter_by(name=cat_name).first()
            if not category:
                category = Category(name=cat_name)
                db.session.add(category)
                db.session.flush()
            if isbn and Book.query.filter_by(isbn=isbn).first():
                errors.append(f'第{idx}行 ISBN({isbn})已存在，已跳过')
                continue
            try:
                total = int(total_count) if total_count else 1
            except:
                total = 1
            book = Book(
                title=title.strip(),
                author=author.strip() if author else '',
                isbn=isbn.strip() if isbn else None,
                category_id=category.id,
                total_count=total,
                available_count=total
            )
            db.session.add(book)
            success += 1
        db.session.commit()
        msg = f'导入完成：成功 {success} 条'
        if errors:
            msg += f'，跳过 {len(errors)} 条'
        return jsonify({'code': 200, 'message': msg, 'errors': errors})
    except Exception as e:
        return jsonify({'code': 500, 'message': f'导入失败: {str(e)}'}), 500


# ---------- 图表统计 ----------
@app.route('/api/stats/category_pie', methods=['GET'])
@token_required
def stats_category_pie(current_user):
    if current_user.role != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    categories = db.session.query(Category.name, func.count(Book.id).label('count')) \
        .outerjoin(Book).group_by(Category.name).all()
    data = [{'name': cat, 'value': cnt} for cat, cnt in categories]
    return jsonify({'code': 200, 'data': data})


@app.route('/api/stats/borrow_trend', methods=['GET'])
@token_required
def stats_borrow_trend(current_user):
    if current_user.role != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    now = datetime.utcnow()
    months = []
    for i in range(11, -1, -1):
        start = (now.replace(day=1) - timedelta(days=i*30)).replace(day=1)
        end = (start + timedelta(days=32)).replace(day=1)
        cnt = BorrowRecord.query.filter(BorrowRecord.borrow_date >= start,
                                        BorrowRecord.borrow_date < end).count()
        months.append({'month': start.strftime('%Y-%m'), 'count': cnt})
    return jsonify({'code': 200, 'data': months})


@app.route('/api/stats/overview', methods=['GET'])
@token_required
def stats_overview(current_user):
    if current_user.role != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    now = datetime.utcnow()
    total_books = Book.query.count()
    borrowed_count = BorrowRecord.query.filter_by(status='borrowed').count()
    overdue_count = BorrowRecord.query.filter(
        BorrowRecord.status == 'borrowed',
        BorrowRecord.borrow_due_date < now
    ).count()
    total_users = User.query.count()
    total_fines = db.session.query(func.sum(BorrowRecord.fine)).filter(
        BorrowRecord.fine_paid == False).scalar() or 0
    return jsonify({
        'code': 200,
        'data': {
            'total_books': total_books,
            'borrowed_count': borrowed_count,
            'overdue_count': overdue_count,
            'total_users': total_users,
            'total_fines': round(total_fines, 2)
        }
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)