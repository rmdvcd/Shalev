// Pantallas de licencia: copiar códigos, seleccionar campos de solo lectura y recalcular el precio.
// Todo vive aquí y no en atributos onclick/onchange ni en un <script> incrustado porque la CSP del servidor
// es `script-src 'self'`: el navegador descarta los manejadores en línea y el cálculo del precio no correría.
(() => {
  const copiarTexto = async (texto) => {
    try {
      await navigator.clipboard.writeText(texto);
      return true;
    } catch {
      return false;
    }
  };

  // El botón conserva su etiqueta original para restaurarla, igual que hacía el manejador en línea.
  const confirmar = (boton, etiqueta) => {
    boton.textContent = 'Copiado';
    setTimeout(() => {
      boton.textContent = etiqueta;
    }, 2000);
  };

  document.addEventListener('click', async (event) => {
    const boton = event.target instanceof Element ? event.target.closest('[data-copiar], [data-copiar-texto]') : null;
    if (!boton) return;
    const campo = boton.dataset.copiar ? document.getElementById(boton.dataset.copiar) : null;
    const texto = boton.dataset.copiarTexto !== undefined ? boton.dataset.copiarTexto : (campo ? campo.value : '');
    if (!texto) return;
    const etiqueta = boton.dataset.etiqueta || boton.textContent;
    boton.dataset.etiqueta = etiqueta;
    if (await copiarTexto(texto)) confirmar(boton, etiqueta);
  });

  for (const campo of document.querySelectorAll('[data-seleccionar]')) {
    campo.addEventListener('click', () => campo.select());
  }

  // Cálculo estimado del precio: mismas tarifas que la tabla canónica del servidor. La cifra definitiva la
  // vuelve a calcular el servidor al generar la solicitud; esto solo evita que discrepen en pantalla.
  const formulario = document.getElementById('form-licencia');
  const tipoSelect = document.getElementById('campo-tipo');
  const secundariasInput = document.getElementById('campo-secundarias');
  if (!formulario || !tipoSelect || !secundariasInput) return;

  const esAmplia = formulario.dataset.amplia === 'true';
  const esRecupera = formulario.dataset.recupera === 'true';
  const secundariasPrevias = parseInt(formulario.dataset.secundariasPrevias || '0', 10) || 0;

  const preciosBase = {
    MENSUAL: 6000,
    SEMESTRAL: 30000,
    ANUAL: 50000,
    PERPETUA: 90000,
  };

  const preciosSec = {
    MENSUAL: 1000,
    SEMESTRAL: 5000,
    ANUAL: 9000,
    PERPETUA: 17000,
  };

  const cup = (valor) => valor.toLocaleString('es-CU', { minimumFractionDigits: 2 }) + ' CUP';
  const texto = (id, valor) => {
    const nodo = document.getElementById(id);
    if (nodo) nodo.textContent = valor;
  };

  const actualizar = () => {
    const tipo = tipoSelect.value;
    const secundarias = parseInt(secundariasInput.value || '0', 10) || 0;
    const tarjeta = document.getElementById('importe-pagar');

    if (esRecupera) {
      texto('precio-base-calc', '0.00 CUP');
      texto('precio-sec-calc', '0.00 CUP');
      texto('precio-total-calc', '0.00 CUP (Gratis)');
      if (tarjeta) tarjeta.textContent = '0.00 CUP (Gratis)';
      return;
    }

    if (esAmplia) {
      const adicionales = Math.max(0, secundarias - secundariasPrevias);
      const totalSecundarias = adicionales * (preciosSec[tipo] || 0);
      texto('precio-base-calc', '0.00 CUP (Ya activa)');
      texto('precio-sec-calc', cup(totalSecundarias));
      texto('precio-total-calc', cup(totalSecundarias));
      if (tarjeta) tarjeta.textContent = cup(totalSecundarias);
      return;
    }

    const base = preciosBase[tipo] || 6000;
    const totalSecundarias = Math.max(0, secundarias) * (preciosSec[tipo] || 0);
    const total = base + totalSecundarias;
    texto('precio-base-calc', cup(base));
    texto('precio-sec-calc', cup(totalSecundarias));
    texto('precio-total-calc', cup(total));
    if (tarjeta) tarjeta.textContent = cup(total);
  };

  tipoSelect.addEventListener('change', actualizar);
  secundariasInput.addEventListener('input', actualizar);
  actualizar();
})();
