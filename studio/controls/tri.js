/* Optional behaviour for native controls. No generated focusable copies. */
function setupTri(root=document){
  for(const z of root.querySelectorAll('.tri-zone')){
    function pulse(e){
      const el=e.target.closest('.tri')
      if(!el||el.matches(':disabled,[aria-disabled=true],:has(:disabled)')||el.classList.contains('tri-fire')||matchMedia('(prefers-reduced-motion: reduce)').matches)return
      el.classList.add('tri-fire')
      // Restart the short shot even if hover was already held.
      el.getAnimations({subtree:true}).filter(a=>a.animationName==='tri-pulse').forEach(a=>a.currentTime=0)
    }
    z.addEventListener('pointerdown',pulse)
    z.addEventListener('animationend',e=>e.target.classList.remove('tri-fire'))
    z.addEventListener('animationcancel',e=>e.target.classList.remove('tri-fire'))
    for(const sw of z.querySelectorAll('[role=switch]')){
      sw.addEventListener('click',()=>{sw.setAttribute('aria-checked',sw.getAttribute('aria-checked')!=='true');sw.dispatchEvent(new Event('change',{bubbles:true}))})
    }
    for(const input of z.querySelectorAll('.slider input')){
      const out=input.parentElement.querySelector('output')
      if(out){const set=()=>out.textContent=input.value+(input.dataset.unit||'');input.addEventListener('input',set);set()}
    }
    for(const list of z.querySelectorAll('[role=tablist]')){
      const tabs=Array.from(list.querySelectorAll('[role=tab]'))
      const enabled=t=>!t.disabled&&t.getAttribute('aria-disabled')!=='true'
      if(!tabs.some(enabled))continue
      const select=t=>tabs.forEach(b=>{
        b.setAttribute('aria-selected',b===t);b.tabIndex=b===t?0:-1
        document.getElementById(b.getAttribute('aria-controls')).hidden=b!==t
      })
      for(const b of tabs){
        b.addEventListener('click',()=>enabled(b)&&select(b))
        b.addEventListener('keydown',e=>{
          const active=tabs.filter(enabled)
          if(!active.length)return
          const right=getComputedStyle(list).direction==='rtl'?-1:1
          const delta={ArrowRight:right,ArrowLeft:-right,Home:0,End:0}[e.key]
          if(delta===undefined)return
          e.preventDefault()
          const t=active[e.key==='Home'?0:e.key==='End'?active.length-1:(active.indexOf(b)+delta+active.length)%active.length]
          t.focus();t.click()
        })
      }
      select(tabs.find(b=>enabled(b)&&b.getAttribute('aria-selected')==='true')||tabs.find(enabled))
    }
    for(const box of z.querySelectorAll('[data-volume]')){
      const b=box.querySelector('button'),sl=box.querySelector('input')
      let previous=50
      const sync=()=>{b.setAttribute('aria-pressed',sl.value==='0');if(+sl.value)previous=sl.value;box.dispatchEvent(new CustomEvent('gain',{detail:sl.value/100}))}
      sl.addEventListener('input',sync)
      b.onclick=()=>{sl.value=sl.value==='0'?previous:0;sl.dispatchEvent(new Event('input',{bubbles:true}))}
      sync()
    }
  }
}
