import sqlite3
import tornado.ioloop
import tornado.web

DB_PATH = "DB/prefeitura_eventos.db"

def get_db():
    return sqlite3.connect(DB_PATH)

class EventoHandler(tornado.web.RequestHandler):
    def get(self):
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("SELECT id, nome, data_evento FROM eventos")
        eventos = cursor.fetchall()

        conn.close()
        self.render("eventos.html", eventos=eventos, evento=None)

    def post(self):
        id = self.get_argument("id", None)
        nome = self.get_argument("nome")
        data_evento = self.get_argument("data_evento")
        servidor_id = self.get_argument("servidor_id")
        local_id = self.get_argument("local_id")

        conn = get_db()
        cursor = conn.cursor()

        if id:
            cursor.execute("""
                UPDATE eventos
                SET nome = ?, data_evento = ?, servidor_id = ?, local_id = ?
                WHERE id = ?
            """, (nome, data_evento, servidor_id, local_id, id))
        else:
            cursor.execute("""
                INSERT INTO eventos (nome, data_evento, servidor_id, local_id)
                VALUES (?, ?, ?, ?)
            """, (nome, data_evento, servidor_id, local_id))

        conn.commit()
        conn.close()

        self.redirect("/")

class EditarEventoHandler(tornado.web.RequestHandler):
    def get(self, id):
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM eventos WHERE id = ?", (id,))
        evento = cursor.fetchone()

        cursor.execute("SELECT id, nome, data_evento FROM eventos")
        eventos = cursor.fetchall()

        conn.close()
        self.render("eventos.html", eventos=eventos, evento=evento)

class DeletarEventoHandler(tornado.web.RequestHandler):
    def get(self, id):
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM eventos WHERE id = ?", (id,))
        conn.commit()
        conn.close()

        self.redirect("/")

def make_app():
    return tornado.web.Application(
        [
            (r"/", EventoHandler),
            (r"/editar/([0-9]+)", EditarEventoHandler),
            (r"/deletar/([0-9]+)", DeletarEventoHandler),
        ],
        template_path="templates",
        debug=True
    )

if __name__ == "__main__":
    app = make_app()
    app.listen(8888)
    print("Servidor rodando em http://localhost:8888")
    tornado.ioloop.IOLoop.current().start()

