// Native menus for demo-derived values, including previously imported filters.
export const other=':other:';
export function choiceMenu(input, values, selected, t, onChange, options={}) {
  const {format=v=>v,required=false,numeric=false,custom='customValue',hint='exactValue'}=options;
  const current=String(selected??'');
  const items=new Set(values.map(String).filter(Boolean));
  if(current) items.add(current);
  const customKey=items.has(other)?'\u0001':other;
  const nodes=Array.from(items,value=>new Option(format(value),value));
  if(!required) nodes.unshift(new Option(t('any'),''));
  else if(!current) nodes.unshift(new Option(t('chooseOne'),''));
  input.replaceChildren(...nodes,new Option(t(custom),customKey));
  input.value=current;
  input.onchange=()=>{
    let value=input.value;
    if(value===customKey) {
      input.value=current;
      const typed=prompt(t(hint));
      if(typed===null)return;
      value=typed.trim();
      if(!value || value.length>64 || /[\u0000-\u001f\u007f]/.test(value) ||
        (numeric && (!/^\d+$/.test(value) || !Number.isSafeInteger(Number(value)) || Number(value)<1))) {
        alert(t(hint));
        return;
      }
      if(numeric)value=String(Number(value));
    }
    if(value===current)return;
    choiceMenu(input,values,value,t,onChange,options);
    onChange(numeric && value?Number(value):value);
  };
}
