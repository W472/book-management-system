import jwt
import datetime
from functools import wraps
from flask import request, jsonify, current_app
from models import User
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt()

def generate_token(user_id):
    payload = {
        'user_id': user_id,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=1)
    }
    return jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'code': 401, 'message': '缺少认证token'}), 401
        try:
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = User.query.get(data['user_id'])
            if not current_user:
                raise Exception('用户不存在')
        except Exception as e:
            return jsonify({'code': 401, 'message': f'token无效: {str(e)}'}), 401
        return f(current_user, *args, **kwargs)
    return decorated