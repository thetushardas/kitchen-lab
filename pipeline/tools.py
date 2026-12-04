"""Interactive calculators. They use only numbers the visitor types in: no invented facts."""

_FMT = """function inr(n){return '\u20b9'+Math.round(n).toLocaleString('en-IN');}
function num(id){var v=parseFloat(document.getElementById(id).value);return isFinite(v)&&v>=0?v:NaN;}
function show(html){document.getElementById('out').innerHTML=html;}"""


def _field(id_, label, value, step="any", hint=""):
    h = f'<span class="small">{hint}</span>' if hint else ""
    return f'<div><label for="{id_}">{label}</label><input id="{id_}" type="number" inputmode="decimal" min="0" step="{step}" value="{value}">{h}</div>'


LPG_JS = _FMT + """
function calcLpg(i){
  var perKg=i.price/i.kg, lpg=i.h*30*i.burn*perKg, ind=i.ih*30*(i.watts/1000)*i.tariff;
  return {lpg:lpg, ind:ind, diff:lpg-ind};
}
function run(){
  var i={price:num('price'),kg:num('kg'),burn:num('burn'),h:num('h'),watts:num('watts'),tariff:num('tariff'),ih:num('ih')};
  for(var k in i){if(!(i[k]>=0)||(k==='kg'&&i[k]===0)){show('Please fill every box with a valid number.');return;}}
  var r=calcLpg(i), cheaper=r.diff>0?'induction':'LPG', gap=Math.abs(r.diff);
  show('LPG: <b>'+inr(r.lpg)+'</b> per month<br>Induction: <b>'+inr(r.ind)+'</b> per month<br>On these numbers, <b>'+cheaper+'</b> is cheaper by about '+inr(gap)+' a month ('+inr(gap*12)+' a year).');
}
document.getElementById('go').addEventListener('click',run);run();"""

APPL_JS = _FMT + """
function calcAppl(i){var kwh=i.w/1000*i.h*i.d;return {kwh:kwh,cost:kwh*i.t};}
function run(){
  var i={w:num('w'),h:num('h'),d:num('d'),t:num('t')};
  for(var k in i){if(!(i[k]>=0)){show('Please fill every box with a valid number.');return;}}
  var r=calcAppl(i);
  show('Energy used: <b>'+r.kwh.toFixed(1)+' units (kWh)</b> per month<br>Running cost: <b>'+inr(r.cost)+'</b> per month, about '+inr(r.cost*12)+' a year.');
}
document.getElementById('go').addEventListener('click',run);run();"""

TCO_JS = _FMT + """
function calcTco(i){var perYear=i.price/i.years+i.service+i.run;return {perYear:perYear,perMonth:perYear/12,total:i.price+(i.service+i.run)*i.years};}
function run(){
  var i={price:num('price'),years:num('years'),service:num('service'),run:num('run')};
  for(var k in i){if(!(i[k]>=0)||(k==='years'&&i[k]===0)){show('Please fill every box with a valid number.');return;}}
  var r=calcTco(i);
  show('True cost: <b>'+inr(r.perYear)+'</b> per year (<b>'+inr(r.perMonth)+'</b> per month)<br>Over '+i.years+' years you would spend about '+inr(r.total)+' in total.');
}
document.getElementById('go').addEventListener('click',run);run();"""


def _page(fields, js):
    return ('<div class="calc">' + fields + '<p><button id="go" style="padding:10px 18px;border:0;border-radius:8px;background:var(--accent);color:#fff;font:600 16px system-ui;cursor:pointer">Calculate</button></p>'
            '<div class="result" id="out" aria-live="polite"></div></div><script>' + js + '</script>')


TOOLS = [
    {"slug": "lpg-vs-induction-cost", "title": "LPG vs induction cooking cost calculator",
     "desc": "Compare your monthly cooking cost on an LPG burner and an induction cooktop using your own prices.",
     "html": _page(
         '<div class="row">' + _field("price", "LPG cylinder price you pay (\u20b9)", 900) + _field("kg", "Cylinder weight (kg)", 14.2) + '</div>'
         '<div class="row">' + _field("burn", "Burner LPG use (kg per hour)", 0.25, hint="Example value. Check your burner rating or measure it.") + _field("h", "Cooking hours per day on LPG", 2) + '</div>'
         '<div class="row">' + _field("watts", "Induction power used (watts)", 1800, hint="Example value. See the cooktop label.") + _field("ih", "Hours per day on induction for the same cooking", 2, hint="Induction is often faster, so this may be lower.") + '</div>'
         + _field("tariff", "Your electricity price (\u20b9 per unit)", 7, hint="Example value. See your bill."), LPG_JS)},
    {"slug": "appliance-electricity-cost", "title": "Appliance electricity running cost calculator",
     "desc": "Find out what any kitchen appliance costs to run per month, from its wattage and your tariff.",
     "html": _page(
         '<div class="row">' + _field("w", "Appliance power (watts)", 750, hint="Example value. See the appliance label.") + _field("h", "Hours used per day", 1) + '</div>'
         '<div class="row">' + _field("d", "Days used per month", 30) + _field("t", "Electricity price (\u20b9 per unit)", 7, hint="Example value. See your bill.") + '</div>', APPL_JS)},
    {"slug": "true-cost-of-ownership", "title": "Appliance true cost of ownership calculator",
     "desc": "Add purchase price, servicing and running costs to see what an appliance really costs per year.",
     "html": _page(
         '<div class="row">' + _field("price", "Purchase price (\u20b9)", 8000) + _field("years", "Years you expect to use it", 7) + '</div>'
         '<div class="row">' + _field("service", "Servicing / filters / consumables per year (\u20b9)", 800) + _field("run", "Electricity or fuel per year (\u20b9)", 1500) + '</div>', TCO_JS)},
]
