"""LabAgenda - sistema de agendamento de laboratorios de informatica.

Armazena reservas em SQLite e impede sobreposicao de horarios no mesmo laboratorio.
"""
import sqlite3
from datetime import datetime

SCHEMA = """
CREATE TABLE IF NOT EXISTS laboratorio (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL UNIQUE,
    capacidade INTEGER NOT NULL CHECK (capacidade > 0)
);
CREATE TABLE IF NOT EXISTS reserva (
    id INTEGER PRIMARY KEY,
    laboratorio_id INTEGER NOT NULL REFERENCES laboratorio(id),
    responsavel TEXT NOT NULL,
    disciplina TEXT NOT NULL,
    inicio TEXT NOT NULL,
    fim TEXT NOT NULL,
    cancelada INTEGER NOT NULL DEFAULT 0
);
"""

FORMATO = "%Y-%m-%d %H:%M"


class ReservaInvalida(Exception):
    """Erro levantado quando uma reserva nao pode ser criada."""


class LabAgenda:
    def __init__(self, caminho=":memory:"):
        self.conn = sqlite3.connect(caminho)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)

    def cadastrar_laboratorio(self, nome, capacidade):
        self.conn.execute(
            "INSERT INTO laboratorio (nome, capacidade) VALUES (?, ?)",
            (nome, capacidade),
        )
        self.conn.commit()

    def _id_laboratorio(self, nome):
        linha = self.conn.execute(
            "SELECT id FROM laboratorio WHERE nome = ?", (nome,)
        ).fetchone()
        if linha is None:
            raise ReservaInvalida(f"Laboratorio '{nome}' nao cadastrado")
        return linha["id"]

    @staticmethod
    def _converter(texto):
        try:
            return datetime.strptime(texto, FORMATO)
        except ValueError as erro:
            raise ReservaInvalida(f"Data/hora invalida: {texto}") from erro

    def existe_conflito(self, lab_id, inicio, fim):
        """Verifica se algum intervalo ativo se sobrepoe ao pedido."""
        linha = self.conn.execute(
            """SELECT COUNT(*) AS n FROM reserva
               WHERE laboratorio_id = ? AND cancelada = 0
                 AND inicio < ? AND fim > ?""",
            (lab_id, fim, inicio),
        ).fetchone()
        return linha["n"] > 0

    def reservar(self, laboratorio, responsavel, disciplina, inicio, fim):
        ini = self._converter(inicio)
        fi = self._converter(fim)
        if fi <= ini:
            raise ReservaInvalida("O fim deve ser posterior ao inicio")
        lab_id = self._id_laboratorio(laboratorio)
        ini_txt, fim_txt = ini.strftime(FORMATO), fi.strftime(FORMATO)
        if self.existe_conflito(lab_id, ini_txt, fim_txt):
            raise ReservaInvalida("Ja existe reserva nesse horario")
        cursor = self.conn.execute(
            """INSERT INTO reserva (laboratorio_id, responsavel, disciplina, inicio, fim)
               VALUES (?, ?, ?, ?, ?)""",
            (lab_id, responsavel, disciplina, ini_txt, fim_txt),
        )
        self.conn.commit()
        return cursor.lastrowid

    def cancelar(self, reserva_id):
        cursor = self.conn.execute(
            "UPDATE reserva SET cancelada = 1 WHERE id = ? AND cancelada = 0",
            (reserva_id,),
        )
        self.conn.commit()
        return cursor.rowcount == 1

    def horas_por_laboratorio(self):
        """Soma, em horas, das reservas ativas de cada laboratorio."""
        linhas = self.conn.execute(
            """SELECT l.nome, r.inicio, r.fim FROM reserva r
               JOIN laboratorio l ON l.id = r.laboratorio_id
               WHERE r.cancelada = 0"""
        ).fetchall()
        totais = {}
        for linha in linhas:
            delta = self._converter(linha["fim"]) - self._converter(linha["inicio"])
            totais[linha["nome"]] = totais.get(linha["nome"], 0) + delta.total_seconds() / 3600
        return totais
