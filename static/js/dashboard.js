/* dashboard.js - improved: fixed-card layout, expand/collapse, robust charts */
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
  const applySampleBtn = $('#applySampleBtn');
  const resetSampleBtn = $('#resetSampleBtn');

  const resultsChart = document.getElementById('resultsChart');

  let mode = 'model';
  let lastRows = [];
  let chart = null;
  let currentChartType = 'bar';

  function setMode(m){
    mode = m;
    if(m === 'ai'){
      aiModeBtn.classList.add('bg-indigo-600');
      aiModeBtn.classList.remove('bg-slate-700');
      modelModeBtn.classList.remove('bg-indigo-600');
      modelModeBtn.classList.add('bg-slate-700');
    } else {
      modelModeBtn.classList.add('bg-indigo-600');
      modelModeBtn.classList.remove('bg-slate-700');
      aiModeBtn.classList.remove('bg-indigo-600');
      aiModeBtn.classList.add('bg-slate-700');
    }
  }
  aiModeBtn && aiModeBtn.addEventListener('click', ()=> setMode('ai'));
  modelModeBtn && modelModeBtn.addEventListener('click', ()=> setMode('model'));
  setMode('model');

  // sample size handlers
  applySampleBtn && applySampleBtn.addEventListener('click', ()=>{
    alert("Sample size set to " + sampleSize.value);
  });
  resetSampleBtn && resetSampleBtn.addEventListener('click', ()=> {
    sampleSize.value = 200;
    alert("Sample size reset to 200");
  });

  // card expand/collapse logic
  $$('.card-toggle').forEach(btn=>{
    btn.addEventListener('click', ()=> {
      const target = btn.dataset.target;
      const card = document.querySelector(`.card[data-card="${target}"]`);
      if(!card) return;
      const isExpanded = card.classList.toggle('expanded');
      btn.textContent = isExpanded ? 'Collapse' : 'Expand';
      // when expanding, ensure chart resizes
      if(target === 'chart' && chart){
        setTimeout(()=> chart.resize(), 260);
      }
    });
  });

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
        currentChartType = 'bar';
        updateChart(data.rows || [], 'bar');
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
    const sql = sqlOutput.textContent.trim();
    if(!sql){ alert("No SQL to execute"); return; }
    setLoading(executeBtn, true);
    try {
      // For demo: re-run /query/run with model mode using SQL text as input
      const resp = await fetch('/query/run', {
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body: JSON.stringify({ mode: 'model', text: sql })
      });
      const data = await resp.json();
      if(resp.ok){
        renderRows(data.rows || []);
        updateChart(data.rows || [], currentChartType || 'bar');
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
    rows.forEach((r,ri)=>{
      const tr = document.createElement('tr');
      tr.className = (ri%2? 'bg-slate-800':'') + ' border-t border-slate-700';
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

  // Chart update: fixed height, palette, support bar/pie/line
  async function updateChart(rows, chartType='bar'){
    if(!resultsChart) return;
    if(chart){ chart.destroy(); chart = null; }
    if(!rows || rows.length===0) return;

    // pick columns
    const sample = rows[0];
    const cols = Object.keys(sample);
    const labelCol = cols.find(c=>/region|product|date|name|id/i.test(c)) || cols[0];
    const numericCols = cols.filter(c=> typeof sample[c] === 'number');
    const valueCol = numericCols[0] || cols.find(c=>/total|revenue|amount|count|units/i.test(c)) || cols[1] || cols[0];

    const labels = rows.map(r=> String(r[labelCol]||''));
    const data = rows.map(r=> Number(r[valueCol]) || 0);
    const ctx = resultsChart.getContext('2d');

    const palette = [
      'rgba(99,102,241,0.85)',
      'rgba(6,182,212,0.85)',
      'rgba(236,72,153,0.85)',
      'rgba(16,185,129,0.85)',
      'rgba(249,115,22,0.85)'
    ];
    const bg = data.map((_,i)=> palette[i % palette.length]);
    const border = data.map(_=> 'rgba(0,0,0,0.08)');

    if(chartType === 'table'){
      renderRows(rows);
      return;
    }

    const cfg = {
      type: chartType,
      data: {
        labels,
        datasets: [{
          label: valueCol,
          data,
          backgroundColor: bg,
          borderColor: border,
          borderWidth: 1,
        }]
      },
      options: { responsive:true, maintainAspectRatio:false }
    };
    chart = new Chart(ctx, cfg);
    currentChartType = chartType;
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
        updateChart(lastRows, fmt);
      }
    });
  });

  // initial placeholder sizing to ensure Chart.js reads canvas size correctly
  window.addEventListener('load', ()=> {
    setTimeout(()=> {
      if(chart) chart.resize();
    }, 300);
  });

})();
