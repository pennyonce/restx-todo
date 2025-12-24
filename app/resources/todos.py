from flask import request
from flask_restx import fields, Resource

from app.exts import api, db
from app.schemas import todo_schema, todos_schema
from app.models import User, ToDoItem, ToDoStatus

from flask_jwt_extended import get_jwt_identity, jwt_required

todo_ns = api.namespace('todos', description='待办事项操作')

todo_input_model = todo_ns.model('ToDoInput', {
    'title': fields.String(required=True, description='标题'),
    'description': fields.String(description='描述'),
    'status': fields.String(
            description='状态',
            enum=[s.value for s in ToDoStatus],
            default=ToDoStatus.TODO.value
    ),
})

todo_output_model = todo_ns.model('TodoOutput', {
    'id': fields.Integer(description='待办事项id'),
    'title': fields.String(description='标题'),
    'description': fields.String(description='描述'),
    'status': fields.String(description='状态'),
    'created_at': fields.DateTime(description='创建时间'),
    'updated_at': fields.DateTime(description='更新时间'),
    'user_id': fields.Integer(description='用户id'),
})

todo_status_model = todo_ns.model('TodoStatusUpdate', {
    'status': fields.String(
        required=True,
        description='状态',
        enum=[s.value for s in ToDoStatus]
    ),
})


def get_current_user():
    user_id = get_jwt_identity()
    return User.query.get(user_id)


@todo_ns.route('/')
class TodoList(Resource):
    @todo_ns.doc(security='Bearer Auth')
    @jwt_required()
    @todo_ns.response(200, '获取成功', [todo_output_model])
    def get(self):
        # 获取当前用户的所有待办事项
        user = get_current_user()
        todos = ToDoItem.query.filter_by(user_id=user.id).all()
        return todos_schema.dump(todos), 200

    @todo_ns.doc(security='Bearer Auth')
    @jwt_required()
    @todo_ns.expect(todo_input_model)
    @todo_ns.response(200, '获取成功', [todo_output_model])
    @todo_ns.response(400, '数据验证失败')
    def post(self):
        # 创建新的待办事项
        user = get_current_user()
        data = request.json

        # 验证数据
        errors = todo_schema.validate(data)
        if errors:
            return {'errors': errors}, 400

        # 创建待办事项
        todo = ToDoItem(
            title=data['title'],
            description=data.get('description', ''),
            user_id=user.id,
        )

        db.session.add(todo)
        db.session.commit()
        return todo_schema.dump(todo), 201


@todo_ns.route('/<int:todo_id>')
class TodoItem(Resource):
    @todo_ns.doc(security='Bearer Auth')
    @jwt_required()
    @todo_ns.response(200, '获取成功', [todo_output_model])
    @todo_ns.response(400, '待办事项不存在')
    def get(self, todo_id):
        user = get_current_user()
        todo = ToDoItem.query.filter_by(id=todo_id, user_id=user.id).first()
        if not todo:
            todo_ns.abort(404, '待办事项不存在')
        return todo_schema.dump(todo), 200

    @todo_ns.doc(security='Bearer Auth')
    @jwt_required()
    @todo_ns.expect(todo_input_model)
    @todo_ns.response(200, '更新成功', [todo_output_model])
    @todo_ns.response(404, '待办事项不存在')
    def put(self, todo_id):
        user = get_current_user()
        todo = ToDoItem.query.filter_by(id=todo_id, user_id=user.id).first()
        if not todo:
            todo_ns.abort(404, '待办事项不存在')

        data = request.json

        # 验证数据
        try:
            errors = todo_schema.validate(data, partial=True)
            if errors:
                return {'errors': errors}, 400
        except Exception as e:
            return {'error': f'数据验证失败: {str(e)}'}, 400

        if 'title' in data:
            todo.title = data['title']
        if 'description' in data:
            todo.description = data['description']
        if 'status' in data:
            todo.status = data['status']

        db.session.commit()
        return todo_schema.dump(todo), 200

    @todo_ns.doc(security='Bearer Auth')
    @jwt_required()
    @todo_ns.response(204, '删除成功')
    @todo_ns.response(404, '待办事项不存在')
    def delete(self, todo_id):
        user = get_current_user()
        todo = ToDoItem.query.filter_by(id=todo_id, user_id=user.id).first()
        if not todo:
            todo_ns.abort(404, '待办事项不存在')

        db.session.delete(todo)
        db.session.commit()

        return '删除成功', 204

