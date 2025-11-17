/* lightweight dashboard JS */
(function(){
  const $ = s => document.querySelector(s);
  const $$ = s => Array.from(document.querySelectorAll(s));

  const aiModeBtn = $('#aiModeBtn');
  const modelModeBtn = $('#modelModeBtn');
  const nlInput = $('#nlInput');
  const generateBtn = $('#generateBtn');
  const executeBtn = $('#executeBtn');
  const copyBtn = $('#copyBtn');
  const sqlOutput = $('#sqlOutput');
  const dropzone = $('#dropzone');
  const fileInput = $('#fileInput');
  const fileList = $('#fileList');
  const sampleSize = $('#sampleSize');
  const resultsChart = document.getElementById('resultsChart');

  let mode = 'model';
  let lastRows = [];
  let chart = null;

  function setMode(m){
    mode = m;
    if(m === 'ai'){
      aiModeBtn.classList.add('bg-indigo-600');
      modelModeBtn.classList.remove('bg-indigo-600');
      modelModeBtn.classList.add('bg-slate-700');
    } else {
      modelModeBtn.classList.add('bg-indigo-600');
      aiModeBtn.classList.remove('bg-indigo-600');
      aiModeBtn.classList.add('bg-slate-700');
    }
  }
  aiModeBtn && aiModeBtn.addEventListener('click', ()=> setMode('ai'));
  modelModeBtn && modelModeBtn.addEventListener('click', ()=> setMode('model'));
  setMode('model');

  // files
  dropzone && dropzone.addEventListener('click', ()=> fileInput.click());
  dropzone && dropzone.addEventListener('dragover', e => { e.preventDefault(); dropzone.classList.add('dragover'); });
  dropzone && dropzone.addEventListener('dragleave', e => { dropzone.classList.remove('dragover'); });
  dropzone && dropzone.addEventListener('drop', e => {
    e.preventDefault(); dropzone.classList.remove('dragover');
    handleFiles(e.dataTransfer.files);
  });
  fileInput && fileInput.addEventListener('change', e => handleFiles(e.target.files));
  function handleFiles(files){
    if(!files || files.length===0) return;
    fileList.innerHTML = '';
    Array.from(files).forEach(f => {
      const el = document.createElement('div');
      el.className = 'p-2 text-sm';
      el.textContent = `${f.name} (${Math.round(f.size/1024)} KB)`;
      fileList.appendChild(el);
    });
  }

  // generate -> call /query/run
  generateBtn && generateBtn.addEventListener('click', async ()=>{
    const text = nlInput.value.trim();
    if(!text){ alert("Enter a question"); nlInput.focus(); return; }
    setLoading(generateBtn, true);
    try {
      const resp = await fetch('/query/run', {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({ mode, text })
      });
      const data = await resp.json();
      if(resp.ok){
        sqlOutput.textContent = data.sql || data.query || '-- no sql --';
        renderRows(data.rows || []);
        updateChart(data.rows || []);
      } else {
        alert(data.error || "Failed");
      }
    } catch(err){
      console.error(err);
      alert("Request failed: " + (err.message||err));
    } finally {
      setLoading(generateBtn, false);
    }
  });

  executeBtn && executeBtn.addEventListener('click', async ()=>{
    // in this demo generate already returns sample rows; execute can re-run model mode
    const sql = sqlOutput.textContent.trim();
    if(!sql){ alert("No SQL to execute"); return; }
    setLoading(executeBtn, true);
    try {
      // for demo we reuse /query/run with mode=model and pass SQL as text
      const resp = await fetch('/query/run', {
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body: JSON.stringify({ mode: 'model', text: sql })
      });
      const data = await resp.json();
      if(resp.ok){
        renderRows(data.rows || []);
        updateChart(data.rows || []);
      } else {
        alert(data.error || "Execute failed");
      }
    } catch(err){
      console.error(err);
      alert("Execute failed: " + (err.message||err));
    } finally {
      setLoading(executeBtn, false);
    }
  });

  copyBtn && copyBtn.addEventListener('click', ()=>{
    const txt = sqlOutput.textContent || "";
    navigator.clipboard.writeText(txt).then(()=> alert("SQL copied"));
  });

  function setLoading(btn, isLoading){
    if(!btn) return;
    if(isLoading){
      btn.dataset.orig = btn.innerHTML;
      btn.innerHTML = '<i class="fa fa-spinner fa-spin"></i> ...';
      btn.disabled = true;
    } else {
      if(btn.dataset.orig) btn.innerHTML = btn.dataset.orig;
      btn.disabled = false;
    }
  }

  function renderRows(rows){
    lastRows = rows || [];
    const wrap = document.getElementById('queryResultsTable');
    wrap.innerHTML = '';
    if(!rows || rows.length===0){
      wrap.innerHTML = '<div class="text-slate-400">No results</div>';
      return;
    }
    // build table
    const table = document.createElement('table');
    table.className = 'min-w-full';
    const thead = document.createElement('thead');
    const tbody = document.createElement('tbody');
    const cols = Object.keys(rows[0]);
    const trh = document.createElement('tr');
    cols.forEach(c=>{
      const th = document.createElement('th');
      th.className = 'text-left p-2 text-sm text-slate-300';
      th.textContent = c;
      trh.appendChild(th);
    });
    thead.appendChild(trh);
    rows.forEach(r=>{
      const tr = document.createElement('tr');
      tr.className = 'border-t border-slate-700';
      cols.forEach(c=>{
        const td = document.createElement('td');
        td.className = 'p-2 text-sm';
        td.textContent = r[c]===undefined ? '' : r[c];
        tr.appendChild(td);
      });
      tbody.appendChild(tr);
    });
    table.appendChild(thead);
    table.appendChild(tbody);
    wrap.appendChild(table);
  }

  // chart using Chart.js (make sure included in base template or served)
  async function updateChart(rows){
    // clear
    if(!resultsChart) return;
    if(chart){ chart.destroy(); chart = null; }
    if(!rows || rows.length===0){
      return;
    }
    // choose numeric column automatically
    const sample = rows[0];
    const numericCols = Object.keys(sample).filter(k=> typeof sample[k] === 'number');
    let labelCol = Object.keys(sample)[0];
    let valueCol = numericCols.length ? numericCols[0] : Object.keys(sample).find(k=>k.toLowerCase().includes('total')||k.toLowerCase().includes('revenue')) || Object.keys(sample)[1] || Object.keys(sample)[0];
    const labels = rows.map(r=> String(r[labelCol]||''));
    const data = rows.map(r=> Number(r[valueCol]) || 0);
    const ctx = resultsChart.getContext('2d');
    chart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          label: valueCol,
          data,
          backgroundColor: data.map((_,i)=> i%2? 'rgba(99,102,241,0.7)':'rgba(6,182,212,0.7)'),
          borderColor: data.map(_=> 'rgba(255,255,255,0.1)'),
          borderWidth: 1,
        }]
      },
      options: { responsive:true, maintainAspectRatio:false }
    });
  }

  // init: tab buttons
  $$('.tab').forEach(btn=>{
    btn.addEventListener('click', ()=>{
      $$('.tab').forEach(t=>t.classList.remove('active'));
      btn.classList.add('active');
      const fmt = btn.dataset.format;
      if(fmt==='table'){
        renderRows(lastRows);
      } else {
        updateChart(lastRows);
      }
    });
  });

})();
