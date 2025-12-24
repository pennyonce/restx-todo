from flask import request
from flask_restx import fields, Resource
from marshmallow import ValidationError

from app.exts import api, db, jwt
from app.schemas import user_schema, user_register_schema, user_login_schema
from app.models import User

from flask_jwt_extended import create_access_token, get_jwt_identity

user_ns = api.namespace('user', description='用户相关操作')

register_model = user_ns.model('Register', {
    'username': fields.String(required=True, description='用户名'),
    'email': fields.String(required=True, description='邮箱'),
    'password': fields.String(required=True, description='密码'),
    'confirm_password': fields.String(required=True, description='确认密码'),
})

login_model = user_ns.model('Login', {
    'email': fields.String(required=True, description='邮箱'),
    'password': fields.String(required=True, description='密码'),
})

token_model = user_ns.model('Token', {
    'access_token': fields.String(required=True, description='JWT访问令牌'),
    'user': fields.Nested(user_ns.model('UserInfo', {
        'id': fields.Integer,
        'username': fields.String,
        'email': fields.String,
    }))
})


@user_ns.route('/register')
class Register(Resource):
    @user_ns.expect(register_model)
    @user_ns.response(201, '注册成功')
    @user_ns.response(400, '数据验证失败')
    @user_ns.response(500, '服务器内部错误')
    def post(self):
        try:
            # 用户注册
            data = request.json

            errors = user_register_schema.validate(data)
            if errors:
                return {'errors': errors}, 400
            print('--------------------------数据验证成功--------------------------')
            # try:
            #     validated_data = user_register_schema.load(data)
            # except ValidationError as e:
            #     return {'errors': e.messages}, 400

            user = User(
                username=data['username'],
                email=data['email'],
                password=data['password'],
            )
            db.session.add(user)
            db.session.commit()

            return {
                'message': '注册成功',
                'user': user_register_schema.dump(user)
            }, 201
        except Exception as e:
            db.session.rollback()
            user_ns.logger.error(f'注册失败: {str(e)}')
            return {'error': '服务器内部错误'}, 500


@user_ns.route('/login')
class Login(Resource):
    @user_ns.expect(login_model)
    @user_ns.response(200, '登陆成功', token_model)
    @user_ns.response(401, '认证失败')
    def post(self):
        # 用户登录
        data = request.json

        # 验证数据
        errors = user_login_schema.validate(data)
        if errors:
            return {'errors': errors}, 400

        # 查找用户
        user = User.query.filter_by(email=data['email']).first()

        # 验证密码
        if user and user.check_password(data['password']):
            # 创建JWT令牌
            access_token = create_access_token(identity=str(user.id))

            return {
                'access_token': access_token,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                }
            }, 200
        return {'message': '邮箱或密码错误'}, 401
