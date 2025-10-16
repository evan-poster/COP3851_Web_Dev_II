from tortoise import fields, models
from .user import User

class Post(models.Model):
    post_id = fields.IntField(pk=True)
    user = fields.ForeignKeyField("models.User", related_name="posts")

    content = fields.TextField()

    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        table = "posts"

    def __str__(self):
        return f"<Post {self.post_id} by {self.user.username}>"