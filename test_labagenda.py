import unittest

from labagenda import LabAgenda, ReservaInvalida


class TestLabAgenda(unittest.TestCase):
    def setUp(self):
        self.agenda = LabAgenda()
        self.agenda.cadastrar_laboratorio("Lab 1", 30)
        self.agenda.cadastrar_laboratorio("Lab 2", 20)

    def test_reserva_valida(self):
        rid = self.agenda.reservar("Lab 1", "Ana", "Prog I", "2026-03-02 08:00", "2026-03-02 10:00")
        self.assertIsInstance(rid, int)

    def test_conflito_bloqueado(self):
        self.agenda.reservar("Lab 1", "Ana", "Prog I", "2026-03-02 08:00", "2026-03-02 10:00")
        with self.assertRaises(ReservaInvalida):
            self.agenda.reservar("Lab 1", "Bruno", "Prog II", "2026-03-02 09:00", "2026-03-02 11:00")

    def test_fronteira_sem_conflito(self):
        self.agenda.reservar("Lab 1", "Ana", "Prog I", "2026-03-02 08:00", "2026-03-02 10:00")
        self.agenda.reservar("Lab 1", "Bruno", "Prog II", "2026-03-02 10:00", "2026-03-02 12:00")

    def test_laboratorios_independentes(self):
        self.agenda.reservar("Lab 1", "Ana", "Prog I", "2026-03-02 08:00", "2026-03-02 10:00")
        self.agenda.reservar("Lab 2", "Bruno", "Prog II", "2026-03-02 08:00", "2026-03-02 10:00")

    def test_fim_antes_do_inicio(self):
        with self.assertRaises(ReservaInvalida):
            self.agenda.reservar("Lab 1", "Ana", "Prog I", "2026-03-02 10:00", "2026-03-02 08:00")

    def test_data_invalida(self):
        with self.assertRaises(ReservaInvalida):
            self.agenda.reservar("Lab 1", "Ana", "Prog I", "02/03/2026 08:00", "2026-03-02 10:00")

    def test_laboratorio_inexistente(self):
        with self.assertRaises(ReservaInvalida):
            self.agenda.reservar("Lab 9", "Ana", "Prog I", "2026-03-02 08:00", "2026-03-02 10:00")

    def test_cancelamento_libera_horario(self):
        rid = self.agenda.reservar("Lab 1", "Ana", "Prog I", "2026-03-02 08:00", "2026-03-02 10:00")
        self.assertTrue(self.agenda.cancelar(rid))
        self.agenda.reservar("Lab 1", "Bruno", "Prog II", "2026-03-02 08:00", "2026-03-02 10:00")

    def test_cancelar_duas_vezes(self):
        rid = self.agenda.reservar("Lab 1", "Ana", "Prog I", "2026-03-02 08:00", "2026-03-02 10:00")
        self.assertTrue(self.agenda.cancelar(rid))
        self.assertFalse(self.agenda.cancelar(rid))

    def test_horas_por_laboratorio(self):
        self.agenda.reservar("Lab 1", "Ana", "Prog I", "2026-03-02 08:00", "2026-03-02 10:00")
        self.agenda.reservar("Lab 1", "Bruno", "Prog II", "2026-03-03 14:00", "2026-03-03 15:30")
        self.agenda.reservar("Lab 2", "Carla", "Dados", "2026-03-02 08:00", "2026-03-02 09:00")
        totais = self.agenda.horas_por_laboratorio()
        self.assertAlmostEqual(totais["Lab 1"], 3.5)
        self.assertAlmostEqual(totais["Lab 2"], 1.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
