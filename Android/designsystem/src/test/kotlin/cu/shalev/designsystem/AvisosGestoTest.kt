package cu.shalev.designsystem

import cu.shalev.designsystem.component.debeDescartarAviso
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class AvisosGestoTest {
    @Test
    fun descartaAlCruzarElUmbralDeDistanciaEnAmbosSentidos() {
        assertTrue(debeDescartarAviso(-101f, 0f, 100f, 800f))
        assertTrue(debeDescartarAviso(100f, 0f, 100f, 800f))
    }

    @Test
    fun descartaAlSuperarElUmbralDeVelocidadEnAmbosSentidos() {
        assertTrue(debeDescartarAviso(0f, -801f, 100f, 800f))
        assertTrue(debeDescartarAviso(0f, 800f, 100f, 800f))
    }

    @Test
    fun devuelveAlOrigenCuandoNoSeAlcanzaNingunUmbral() {
        assertFalse(debeDescartarAviso(99f, -799f, 100f, 800f))
        assertFalse(debeDescartarAviso(-99f, 799f, 100f, 800f))
    }
}
