// Each puzzle defines speedRange in its own units and consumes the rate in advanceFrame.
(() => {
  const stage = $('stage'), play = $('play'), speed = $('speed');
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let playing = !reducedMotion, frame = 0;
  speed.value = stage.dataset.speed;
  const [slow, fast] = speedRange;
  function playbackRate() {
    // Ease into a geometric ramp for fine control near the slow end.
    const position = speed.valueAsNumber / 100;
    return slow * (fast / slow) ** (position ** 1.25);
  }

  function render() {
    const amount = progress();
    const complete = amount >= 1;
    const running = playing && !complete;
    const label = complete ? 'Replay' : running ? 'Pause' : 'Play';
    if (play.lastElementChild.textContent !== label) play.lastElementChild.textContent = label;
    play.classList.toggle('running', running);
    if (!$('answer2')) $('answer').hidden = $('answer').textContent === '-';
    if (complete !== $('finish').disabled) {
      $('finish').disabled = complete;
      $('result').textContent = complete
        ? [$('answer'), $('answer2')].filter(Boolean).map(el => el.innerText.replaceAll('\n', ' · ')).join(' · ')
        : '';
    }
    $('progress').value = complete ? 1 : amount;
    if (!running) {
      cancelAnimationFrame(frame);
      frame = 0;
    } else if (!frame) {
      frame = requestAnimationFrame(tickPlayer);
    }
    ctx.save();
    draw(canvasWidth, canvasHeight);
    ctx.restore();
  }

  function tickPlayer() {
    frame = 0;
    advanceFrame(playbackRate());
    render();
  }

  function resize() {
    const w = cv.clientWidth, h = cv.clientHeight;
    if (!w || !h) return;
    const scale = Math.max(1, Number(stage.dataset.minWidth) / w, Number(stage.dataset.minHeight) / h);
    const ratio = Math.max(scale, Math.min(devicePixelRatio, 2));
    cv.width = Math.round(w * ratio);
    cv.height = Math.round(h * ratio);
    canvasWidth = Math.round(w * scale);
    canvasHeight = Math.round(h * scale);
    ctx.setTransform(cv.width / canvasWidth, 0, 0, cv.height / canvasHeight, 0, 0);
    render();
  }

  play.onclick = () => {
    if (progress() >= 1) {
      restart();
      playing = true;
    } else {
      playing = !playing;
    }
    render();
  };
  $('reset').onclick = () => {
    restart();
    render();
  };
  // A completed animation stays idle until Replay or a new input.
  stage.addEventListener('change', event => {
    if (event.target !== speed) render();
  });
  $('finish').addEventListener('click', render);
  $('regions')?.addEventListener('click', render);

  const expand = $('expand');
  function toggleStage() {
    const expanded = stage.classList.toggle('expanded');
    expand.title = expanded ? 'Exit expanded view (Esc)' : 'Expand visualization';
    expand.setAttribute('aria-label', expand.title);
    document.querySelectorAll('nav, header, aside, .guide').forEach(el => el.inert = expanded);
    expand.focus({preventScroll: true});
  }
  expand.onclick = toggleStage;
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && stage.classList.contains('expanded')) toggleStage();
    if (event.code !== 'Space' || event.altKey || event.metaKey || event.ctrlKey ||
        event.target.closest('select,input,button,a')) return;
    event.preventDefault();
    if (!event.repeat) play.click();
  });

  let canvasWidth, canvasHeight;
  load();
  new ResizeObserver(resize).observe(cv);
})();
