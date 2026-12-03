"""Pruebas de verificación de raíces de confianza para release (D3)."""

import unittest
from tools.verificacion.verificar_raices_release import (
    CANJE_APP_IDS_PERMITIDOS,
    extraer_app_id_android,
    extraer_raices_android,
    verificar_raices,
)


class RaicesReleaseTest(unittest.TestCase):
    def test_canje_app_id_en_conjunto_permitido(self):
        android_id = extraer_app_id_android()

        self.assertIn(android_id, CANJE_APP_IDS_PERMITIDOS)
        self.assertEqual("SHALEV-ANDROID", android_id)

    def test_extraccion_raices_android(self):
        a_a, a_b = extraer_raices_android()

        # En desarrollo están presentes (como strings, aunque sean vacías/marcadores)
        self.assertIsInstance(a_a, str)
        self.assertIsInstance(a_b, str)

    def test_modo_desarrollo_pasa_sin_errores(self):
        errores = verificar_raices(es_release=False)
        self.assertEqual([], errores)

    def test_modo_release_falla_si_raices_vacias_o_de_prueba(self):
        errores = verificar_raices(es_release=True)
        # Debe reportar un fallo por cada raíz vacía o marcador de prueba.
        self.assertTrue(len(errores) >= 2)
        self.assertTrue(all("Android" in e for e in errores))
