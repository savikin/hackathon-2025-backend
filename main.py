from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from uuid import UUID, uuid4
import io
import segno


class StudentId(BaseModel):
    isu_id: int


class StudentData(BaseModel):
    isu_id: int
    pubkey: str


class SessionId(BaseModel):
    session_id: UUID


class Storage:
    __slots__ = ('students', 'sessions')

    students: dict[int, str]
    sessions: dict[UUID, set[int]]

    def __init__(self):
        self.students = {}
        self.sessions = {}


# connection = connect(":memory:")
# cursor = connection.cursor()
# cursor.execute(("CREATE TABLE IF NOT EXISTS "
#                "student("
#                "isu_id INTEGER PRIMARY KEY,"
#                "pubkey TEXT NOT NULL"
#                ");"))
# cursor.execute(("CREATE TABLE IF NOT EXISTS "
#                "session("
#                "session_id BLOB NOT NULL,"
#                "isu_id INTEGER NOT NULL,"
#                "UNIQUE( session_id, isu_id )"
#                ");"))

storage = Storage()
storage.sessions[UUID("4090ed65-565e-4dd5-9763-67cd4a0356e3")] = set([123456])

app = FastAPI()
templates = Jinja2Templates(directory="templates")


@app.post("/register-student",
          summary="Зарегистрировать студента",
          description="Зарегистрировать студента по ИСУ и ключу",
          tags=['student']
          )
async def register_student(form: StudentData) -> None:
    storage.students[form.isu_id] = form.pubkey


@app.get("/get-students",
         summary="Получить список студентов",
         description="Получить список всех зарегистрированных пар студент — ключ",
         tags=['student']
         )
async def get_students() -> dict[int, str]:
    return storage.students


@app.get("/is-registered",
         summary="Зарегистрирован ли студент",
         description="Зарегистрирвоан ли студент",
         tags=['student']
         )
async def is_registered(id: int, key: str) -> None:
    try:
        if not storage.students[id] == key:
            raise Exception()
    except Exception:
        raise HTTPException(status_code=404, detail="Student not found")


@app.post("/start-session",
          summary="Начало сессии",
          description="Начало сессии",
          tags=['session'])
async def start_session() -> SessionId:
    uuid = uuid4()
    assert uuid not in storage.sessions.keys()
    storage.sessions[uuid] = set()
    return SessionId(session_id=str(uuid))


@app.get("/start-session-withui", response_class=HTMLResponse)
async def read_items(request: Request):
    uuid = uuid4()
    assert uuid not in storage.sessions.keys()
    storage.sessions[uuid] = set()

    qr = segno.make(str(uuid))
    svg = io.BytesIO()
    qr.save(svg, kind='svg', xmldecl=False, svgns=False, omitsize=True)
    svg.seek(0)
    svg = svg.read().decode('utf-8')

    return templates.TemplateResponse(
        request=request, name="template_QR.html", context={"uuid": svg}
    )


@app.post("/attend-session",
          summary="Отметить студента в сессии",
          description="Отметить студента в сессии",
          tags=['session'])
async def attend_session(session_id: UUID, isu_id: int) -> None:
    storage.sessions[session_id].add(isu_id)
    return None


@app.get("/attended-session",
         summary="Посетил ли лекцию студент",
         description="Посетил ли лекцию студент",
         tags=['session'])
async def attended_session(session_id: UUID, isu_id: int) -> None:
    try:
        if isu_id not in storage.sessions[session_id]:
            raise Exception()
    except Exception:
        raise HTTPException(status_code=404, detail="Did not attend")


@app.get("/get-attended-students",
         summary="Получить список студентов, поситивших лекцию",
         description="Получить список студентов, поситивших лекцию, в виде списка их ИСУ ID",
         tags=['session'])
async def attended_session(session_id: UUID) -> list[int]:
    try:
        return list(storage.sessions[session_id])
    except KeyError:
        raise HTTPException(status_code=404, detail="No such session_id")
