export const view=document.querySelector('#view');
export const message=t=>document.querySelector('#message').textContent=t;
export function el(tag,text,parent){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(parent)parent.append(e);return e;}
export function button(parent,text,fn){const b=el('button',text,parent);b.type='button';b.onclick=async()=>{b.disabled=true;try{message('');await fn();}catch(e){message(e.message);}finally{b.disabled=false;}};return b;}
export function field(form,name,label,type='text',max=250,min=1,value=''){const l=el('label',label,form);const e=el(type==='textarea'?'textarea':'input',undefined,l);if(type!=='textarea')e.type=type;e.name=name;e.required=true;e.maxLength=max;e.minLength=min;e.value=value;return e;}
export function select(parent,name,values,current){const e=el('select',undefined,parent);e.name=name;e.setAttribute('aria-label',name);for(const [v,t] of values){const o=el('option',t,e);o.value=v;}e.value=current??values[0][0];return e;}
export function form(parent,label,fn){const f=el('form',undefined,parent);const b=el('button',label,f);b.type='submit';f.onsubmit=async ev=>{ev.preventDefault();b.disabled=true;try{message('');await fn(Object.fromEntries(new FormData(f)));}catch(e){message(e.message);}finally{b.disabled=false;}};return f;}
