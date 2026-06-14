// ── Estado ────────────────────────────────────
    let veiculos = [];
    let gatewaySelected = 'mercadopago';

    // ── Navegação ─────────────────────────────────
    function showSection(id, btn) {
      document.getElementById('hero').style.display = 'none';
      document.querySelectorAll('section').forEach(s => s.classList.remove('active'));
      document.querySelectorAll('nav button').forEach(b => b.classList.remove('active'));
      document.getElementById(id).classList.add('active');
      if (btn) btn.classList.add('active');

      if (id === 'catalogo') loadCatalogo();
      if (id === 'rede') loadRede();
    }

    // ── Toast ─────────────────────────────────────
    function toast(msg, type = 'ok') {
      const t = document.getElementById('toast');
      t.textContent = msg;
      t.className = `show ${type}`;
      setTimeout(() => t.className = '', 3000);
    }

    // ── Formatação ────────────────────────────────
    const brl = v => 'R$ ' + Number(v).toLocaleString('pt-BR', { minimumFractionDigits: 2 });
    const emoji = { 'Flex': '⛽', 'Gasolina': '⛽', 'Elétrico': '⚡', 'Híbrido': '🌿', 'Turbo Flex': '🔥', 'Diesel': '🛢️', 'Álcool': '🌾', 'CVT': '🔄', 'Automático': '🔄', 'Manual': '🕹️' };

    // ── CATÁLOGO ─────────────────────────────────
    async function loadCatalogo() {
      try {
        const r = await fetch('/api/veiculos');
        const data = await r.json();
        veiculos = data.veiculos;
        renderCatalogo(veiculos);
      } catch (e) { toast('Erro ao carregar catálogo', 'fail'); }
    }

    function renderCatalogo(list) {
      const c = document.getElementById('cards-container');
      if (!list.length) { c.innerHTML = '<p style="color:var(--text-muted);grid-column:1/-1;">Nenhum veículo encontrado.</p>'; return; }
      c.innerHTML = list.map(v => `
    <div class="card">
      <div class="card-thumb">${getMarcaEmoji(v.marca)}</div>
      <div class="card-body">
        <div class="card-marca">${v.marca} · ID ${v.id}</div>
        <div class="card-title">${v.modelo} ${v.ano}</div>
        <div class="card-specs">
          <span class="tag">${v.combustivel}</span>
          <span class="tag">${v.cambio}</span>
          <span class="tag">${v.cor}</span>
          ${v.opcionais.length ? `<span class="tag">+${v.opcionais.length} opcionais</span>` : ''}
        </div>
        <div class="card-price">${brl(v.preco)}</div>
        <div class="card-actions">
          <button class="btn btn-outline btn-sm" onclick="openModal(${v.id})">Detalhes</button>
          <button class="btn btn-primary btn-sm" onclick="irParaCompra(${v.id}, ${v.preco})">Comprar</button>
        </div>
      </div>
    </div>
  `).join('');
    }

    function getMarcaEmoji(marca) {
      const map = { Toyota: '🚗', Volkswagen: '🚘', Honda: '🏎️', Fiat: '🚙', Chevrolet: '🚐', Hyundai: '🛻', Jeep: '🚜' };
      return map[marca] || '🚗';
    }

    // ── MODAL ─────────────────────────────────────
    async function openModal(id) {
      const v = veiculos.find(x => x.id == id);
      if (!v) return;
      document.getElementById('modal-marca').textContent = v.marca;
      document.getElementById('modal-titulo').textContent = `${v.modelo} ${v.ano}`;
      document.getElementById('modal-body').innerHTML = `
    <div class="card-specs" style="margin-bottom:1rem;">
      <span class="tag">${v.cor}</span>
      <span class="tag">${v.combustivel}</span>
      <span class="tag">${v.cambio}</span>
      <span class="tag">${v.quilometragem === 0 ? '0 km (novo)' : v.quilometragem + ' km'}</span>
    </div>
    <p style="font-size:0.85rem;color:var(--text-muted);margin-bottom:1.25rem;line-height:1.7;">${v.descricao || 'Sem descrição.'}</p>
    ${v.opcionais.length ? `
      <div style="margin-bottom:1.25rem;">
        <label style="font-family:'DM Mono',monospace;font-size:0.65rem;letter-spacing:0.2em;color:var(--text-muted);">OPCIONAIS</label>
        <div class="card-specs" style="margin-top:0.5rem;">${v.opcionais.map(o => `<span class="tag" style="border-color:rgba(232,200,74,0.3);color:var(--accent);">✓ ${o}</span>`).join('')}</div>
      </div>` : ''}
    <div style="display:flex;justify-content:space-between;align-items:center;">
      <div class="card-price">${brl(v.preco)}</div>
      <button class="btn btn-primary btn-sm" onclick="irParaCompra(${v.id}, ${v.preco});closeModal()">Comprar este veículo</button>
    </div>
  `;
      document.getElementById('modal-overlay').classList.add('open');
    }

    function closeModal(e) {
      if (!e || e.target === document.getElementById('modal-overlay'))
        document.getElementById('modal-overlay').classList.remove('open');
    }

    // ── CADASTRO ──────────────────────────────────
    async function cadastrarVeiculo() {
      const payload = {
        marca: document.getElementById('c-marca').value,
        modelo: document.getElementById('c-modelo').value,
        ano: document.getElementById('c-ano').value,
        cor: document.getElementById('c-cor').value,
        combustivel: document.getElementById('c-combustivel').value,
        cambio: document.getElementById('c-cambio').value,
        preco: document.getElementById('c-preco').value,
        quilometragem: document.getElementById('c-km').value,
        opcionais: document.getElementById('c-opcionais').value.split(',').map(s => s.trim()).filter(Boolean),
        descricao: document.getElementById('c-descricao').value,
      };
      if (!payload.marca || !payload.modelo || !payload.preco) {
        toast('Preencha marca, modelo e preço.', 'fail'); return;
      }
      try {
        const r = await fetch('/api/veiculos', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
        const data = await r.json();
        document.getElementById('cadastro-result').innerHTML = `
      <div class="result-box success" style="margin-top:1rem;">
        <strong style="color:var(--success);">✓ ${data.mensagem}</strong>
        <pre style="margin-top:0.75rem;font-family:'DM Mono',monospace;font-size:0.72rem;color:var(--text-muted);white-space:pre-wrap;">${JSON.stringify(data.veiculo, null, 2)}</pre>
      </div>`;
        toast('Veículo cadastrado!', 'ok');
      } catch (e) { toast('Erro ao cadastrar.', 'fail'); }
    }

    // ── FINANCIAMENTO ─────────────────────────────
    async function simularFinanciamento() {
      const payload = {
        valor: parseFloat(document.getElementById('sim-valor').value),
        modalidade: document.getElementById('sim-modalidade').value,
        num_parcelas: parseInt(document.getElementById('sim-parcelas').value),
      };
      if (!payload.valor) { toast('Informe o valor do veículo.', 'fail'); return; }
      const r = await fetch('/api/financiamento/simular', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
      const d = await r.json();
      document.getElementById('sim-result').innerHTML = `
    <div class="result-box" style="margin-top:1rem;">
      <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:1rem;text-align:center;">
        <div><div style="font-family:'Bebas Neue',sans-serif;font-size:1.5rem;color:var(--accent);">${brl(d.valor_parcela)}</div><div style="font-size:0.7rem;color:var(--text-muted);font-family:'DM Mono',monospace;letter-spacing:0.1em;">PARCELA</div></div>
        <div><div style="font-family:'Bebas Neue',sans-serif;font-size:1.5rem;color:var(--text);">${brl(d.total_pago)}</div><div style="font-size:0.7rem;color:var(--text-muted);font-family:'DM Mono',monospace;letter-spacing:0.1em;">TOTAL PAGO</div></div>
        <div><div style="font-family:'Bebas Neue',sans-serif;font-size:1.5rem;color:var(--accent2);">${brl(d.juros_total)}</div><div style="font-size:0.7rem;color:var(--text-muted);font-family:'DM Mono',monospace;letter-spacing:0.1em;">JUROS TOTAL</div></div>
      </div>
    </div>`;
    }

    // ── COMPRA ────────────────────────────────────
    function irParaCompra(id, preco) {
      document.getElementById('modal-overlay').classList.remove('open');
      showSection('compra', document.querySelectorAll('nav button')[2]);
      document.getElementById('comp-veiculo-id').value = id;
      document.getElementById('comp-preco').value = preco;
      document.getElementById('sim-valor').value = preco;
    }

    async function finalizarCompra() {
      const payload = {
        nome: document.getElementById('comp-nome').value,
        cpf: document.getElementById('comp-cpf').value,
        renda_mensal: parseFloat(document.getElementById('comp-renda').value),
        veiculo_id: document.getElementById('comp-veiculo-id').value,
        veiculo_preco: parseFloat(document.getElementById('comp-preco').value),
        modalidade: document.getElementById('comp-modalidade').value,
        num_parcelas: parseInt(document.getElementById('comp-parcelas').value),
      };

      const r = await fetch('/api/compra/finalizar', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
      const d = await r.json();

      const steps = (d.etapas || []).map(e => `
    <div class="step-item ${e.aprovado || e.valido || e.disponivel || e.sucesso || e.enviado ? 'ok' : 'fail'}">
      <span class="step-icon">${e.aprovado || e.valido || e.disponivel || e.sucesso || e.enviado ? '✓' : '✗'}</span>
      <span><strong>${e.etapa}</strong> — ${e.mensagem || (e.protocolo ? 'Protocolo: ' + e.protocolo : '')}</span>
    </div>`).join('');

      document.getElementById('compra-result').innerHTML = `
    <div class="result-box ${d.sucesso ? 'success' : 'error'}" style="margin-top:1rem;">
      <strong style="color:${d.sucesso ? 'var(--success)' : 'var(--error)'};">
        ${d.sucesso ? '✓ ' + d.mensagem : '✗ ' + d.erro}
      </strong>
      <div class="step-list">${steps}</div>
      ${d.sucesso ? `
        <div style="margin-top:1rem;padding:1rem;background:var(--surface);border-radius:var(--radius);font-family:'DM Mono',monospace;font-size:0.75rem;">
          <div>📄 Contrato: <strong>${d.contrato}</strong></div>
          <div>🔒 Reserva: <strong>${d.reserva}</strong></div>
          <div>🧾 Protocolo: <strong>${d.protocolo}</strong></div>
          <div>📅 Data/Hora: <strong>${d.data_hora}</strong></div>
        </div>` : ''}
    </div>`;
      toast(d.sucesso ? 'Compra finalizada!' : 'Erro na compra', d.sucesso ? 'ok' : 'fail');
    }

    // ── ADAPTER / GATEWAY ─────────────────────────
    function selectGateway(gw) {
      gatewaySelected = gw;
      document.getElementById('gw-mp').classList.toggle('selected', gw === 'mercadopago');
      document.getElementById('gw-ps').classList.toggle('selected', gw === 'pagseguro');
    }

    async function testarGateway() {
      const payload = {
        gateway: gatewaySelected,
        valor: parseFloat(document.getElementById('gw-valor').value) || 50000,
        descricao: document.getElementById('gw-desc').value || 'Compra de veículo',
      };
      const r = await fetch('/api/gateway/pagar', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
      const d = await r.json();
      document.getElementById('gw-result').innerHTML = `
    <div class="result-box ${d.sucesso ? 'success' : 'error'}" style="margin-top:1rem;">
      <div style="font-family:'DM Mono',monospace;font-size:0.75rem;">
        <div>🔌 Gateway: <strong>${d.gateway}</strong></div>
        <div>🆔 Transação: <strong>${d.transacao_id}</strong></div>
        <div>💰 Valor: <strong>${brl(d.valor)}</strong></div>
        <div>📊 Status: <strong style="color:${d.sucesso ? 'var(--success)' : 'var(--error)'};">${d.status}</strong></div>
      </div>
    </div>`;
    }

    // ── REDE ──────────────────────────────────────
    async function loadRede() {
      const r = await fetch('/api/rede/resumo');
      const d = await r.json();
      document.getElementById('stat-veiculos').textContent = d.total_veiculos;
      document.getElementById('stat-filiais').textContent = d.filiais.length;
      document.getElementById('stat-fat').textContent = 'R$' + (d.faturamento_potencial / 1e6).toFixed(1) + 'M';
      document.getElementById('filiais-list').innerHTML = d.filiais.map((f, i) => `
    <div class="filial-item">
      <div class="filial-dot" style="background:hsl(${i * 47 % 360},70%,60%);"></div>
      <span>${f}</span>
    </div>`).join('');
    }

    // ── Init ──────────────────────────────────────
    const emojis_marca = null;
    loadCatalogo();