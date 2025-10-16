# /auth/signup	POST	Accepts email/password, creates user, sets session cookie (HTTPOnly, Secure in prod).
# /auth/login	POST	Validates credentials, creates session, sets cookie.
# /auth/logout	POST	Requires valid session, deletes session from Redis, clears cookie.
# /auth/me	GET	Returns current user info (protected).
# /auth/change-password	POST	Requires valid CSRF token + old/new passwords; updates hash and invalidates other sessions.

from fastapi import APIRouter, Form, Depends
from fastapi.responses import JSONResponse, Response
from starlette.requests import Request

from passlib.hash import bcrypt
from tortoise.exceptions import IntegrityError

from backend.app.models import User
from backend.config import app, SESSION_COOKIE
from backend.dependencies import get_current_user, UserCtx

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
)

@router.post("/signup")
async def post_signup(
    request: Request,
    fname=Form(...),
    lname=Form(...),
    email=Form(...),
    password=Form(...),
    password_confirmation=Form(...),
    username=Form(...),
):
    if password != password_confirmation:
        return JSONResponse(
            {"error": "Passwords do not match"},
            status_code=400
        )

    try:
        user = User(
            username=username,
            fname=fname,
            lname=lname,
            email=email,
        )
        user.set_password(password)
        await user.save()

        session_manager = request.app.state.session_manager
        session = await session_manager.create_session(user.user_id)

        response = JSONResponse({"msg": "User created successfully"})
        response.set_cookie(
            key=SESSION_COOKIE,
            value=session.id,
            httponly=True,
            secure=False,  # Set to True in production
            samesite="lax",
            max_age=7*24*60*60,  # 7 days
        )
        return response

    except IntegrityError:
        return JSONResponse(
            {"error": "Username or email already exists"},
            status_code=400
        )

@router.get("/redis-set-test")
async def redis_set_test(request: Request):
    redis_conn = request.app.state.kv_store
    await redis_conn.set("user:var1:2324234", "hello world")
    return {"msg": "Key successfully set"}

@router.get("/redis-get-test")
async def redis_get_test(request: Request):
    redis_conn = request.app.state.kv_store
    list_of_keys = await redis_conn.keys("user:var1:*")
    return {"redis_keys": list_of_keys}

@router.post("/login")
async def post_login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
):
    user = await User.get_or_none(email=email)
    if not user or not user.verify_password(password):
        return JSONResponse({"error": "Invalid credentials"}, status_code=401)

    session_manager = request.app.state.session_manager
    session = await session_manager.create_session(user.user_id)

    response = JSONResponse({
        "user": {
            "fname": user.fname,
            "lname": user.lname,
            "username": user.username,
            "email": user.email
        }
    })
    response.set_cookie(
        key=SESSION_COOKIE,
        value=session.id,
        httponly=True,
        secure=False,  # Set to True in production
        samesite="lax",
        max_age=7*24*60*60,  # 7 days
    )
    return response


@router.post("/logout")
async def post_logout(request: Request):
    session_id = request.cookies.get(SESSION_COOKIE)
    if session_id:
        session_manager = request.app.state.session_manager
        await session_manager.delete_session(session_id)

    response = Response()
    response.delete_cookie(SESSION_COOKIE)
    return response


@router.get("/me")
async def get_me(ctx: UserCtx = Depends(get_current_user)):
    return {
        "fname": ctx.user.fname,
        "lname": ctx.user.lname,
        "username": ctx.user.username,
        "email": ctx.user.email
    }


@router.post("/change-password")
async def change_password(
    request: Request,
    old_password: str = Form(...),
    new_password: str = Form(...),
    new_password_confirmation: str = Form(...),
    ctx: UserCtx = Depends(get_current_user)
):
    if new_password != new_password_confirmation:
        return JSONResponse({"error": "New passwords do not match"}, status_code=400)

    if not ctx.user.verify_password(old_password):
        return JSONResponse({"error": "Invalid old password"}, status_code=400)

    ctx.user.set_password(new_password)
    await ctx.user.save()

    # Invalidate other sessions
    import json
    redis = request.app.state.kv_store
    current_session_id = ctx.session.id
    user_id = str(ctx.user.user_id)
    cursor = 0
    while True:
        cursor, keys = await redis.scan(cursor=cursor, match="session:*", count=100)
        for key in keys:
            data_str = await redis.get(key)
            if data_str:
                data = json.loads(data_str)
                if str(data.get("user_id")) == user_id and key != current_session_id:
                    await redis.delete(key)
        if cursor == 0:
            break

    return JSONResponse({"msg": "Password changed successfully"})
