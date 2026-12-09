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

AIRFRYER_JS = _FMT + """
function calcAirFryer(i){var units=i.w/1000*(i.minutes/60)*i.days;return {units:units,cost:units*i.tariff};}
function run(){var i={w:num("w"),minutes:num("minutes"),days:num("days"),tariff:num("tariff")};
for(var k in i){if(!(i[k]>=0)){show("Please enter valid non-negative numbers.");return;}}
var r=calcAirFryer(i);show("Estimated energy: <b>"+r.units.toFixed(2)+" kWh</b> per month<br>Estimated cost: <b>"+inr(r.cost)+"</b> per month.");}
document.getElementById("go").addEventListener("click",run);run();"""

CAPACITY_JS = _FMT + """
function calcBatches(i){if(i.capacity<=0){return null;}var batches=Math.ceil(i.food/i.capacity);return {batches:batches,remaining:(batches*i.capacity)-i.food};}
function run(){var i={people:num("people"),grams:num("grams"),capacity:num("capacity")};
if(!(i.people>0&&i.grams>0&&i.capacity>0)){show("Enter household size, portion weight and usable basket capacity above zero.");return;}
var r=calcBatches({food:i.people*i.grams,capacity:i.capacity*1000});
show("Food per cooking batch: <b>"+(i.people*i.grams).toLocaleString("en-IN")+" g</b><br>Estimated batches: <b>"+r.batches+"</b><br>Unused capacity in the final batch: about "+Math.round(r.remaining)+" g.");}
document.getElementById("go").addEventListener("click",run);run();"""

TOOLS.extend([
    {"slug": "air-fryer-electricity-cost", "title": "Air fryer electricity cost calculator",
     "desc": "Estimate monthly air-fryer electricity use from rated watts, minutes per day and your tariff. This assumes full rated power; thermostat cycling can make actual use lower.",
     "html": _page(
         '<div class="row">' + _field("w", "Rated power (watts)", 1500) + _field("minutes", "Minutes used per day", 30) + '</div>'
         + '<div class="row">' + _field("days", "Days used per month", 30) + _field("tariff", "Your electricity price (₹ per unit)", 8) + '</div>', AIRFRYER_JS)},
    {"slug": "air-fryer-capacity-planner", "title": "Air fryer capacity and batch planner",
     "desc": "Estimate how many batches you may need using your household size, portion weight and the model’s usable basket capacity.",
     "html": _page(
         '<div class="row">' + _field("people", "People to serve", 3, step="1") + _field("grams", "Food per person (grams)", 200) + '</div>'
         + _field("capacity", "Usable food capacity per batch (kg)", 0.6, hint="Use the manufacturer’s stated basket or food capacity, not just the outer bowl volume."), CAPACITY_JS)},
])


# Everyday home tools: calculations stay in the browser; checklist state stays on this device.
MEAL_PLANNER_HTML = """
<div class="calc">
  <p class="small">Scale a recipe from its original serving size. This changes quantities only; it does not validate cooking times or food safety.</p>
  <div class="row"><div><label for="serves">Original servings</label><input id="serves" type="number" min="1" step="1" value="4"></div><div><label for="target">People to serve</label><input id="target" type="number" min="1" step="1" value="3"></div></div>
  <div><label for="ingredients">Ingredients and quantities (one per line)</label><textarea id="ingredients" rows="6" style="width:100%;padding:12px;border:1px solid var(--line);border-radius:12px;background:var(--paper);color:var(--ink)" placeholder="Rice — 2 cups&#10;Dal — 1 cup&#10;Tomatoes — 2"></textarea></div>
  <button id="scale" type="button">Scale recipe</button><div class="result" id="meal-out" aria-live="polite">Enter ingredients to create a scaled list.</div>
</div>
<script>
(function(){
var btn=document.getElementById('scale');
btn.addEventListener('click',function(){
 var base=Number(document.getElementById('serves').value), target=Number(document.getElementById('target').value);
 var lines=document.getElementById('ingredients').value.split(/\\r?\\n/).map(function(x){return x.trim();}).filter(Boolean);
 var out=document.getElementById('meal-out');
 if(!(base>0&&target>0)||!lines.length){out.textContent='Enter positive serving counts and at least one ingredient.';return;}
 var factor=target/base;
 out.innerHTML='<strong>Scaled for '+target+' people (×'+factor.toFixed(2)+')</strong><ul>'+lines.map(function(line){return '<li>'+line.replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];})+'</li>';}).join('')+'</ul><p class="small">Multiply each listed quantity by '+factor.toFixed(2)+'. Review seasoning and cooking instructions separately.</p>';
});
})();
</script>
"""

CLEANING_PLANNER_HTML = """
<div class="calc">
 <p>Tick off routine tasks as you complete them. Your checklist is saved only in this browser on this device.</p>
 <div id="clean-list" class="checklist">
  <label class="check"><input type="checkbox" data-task="Kitchen counters"> Kitchen counters and sink</label>
  <label class="check"><input type="checkbox" data-task="Stovetop"> Stovetop and splashback</label>
  <label class="check"><input type="checkbox" data-task="Bathroom surfaces"> Bathroom surfaces</label>
  <label class="check"><input type="checkbox" data-task="Floors"> Sweep or vacuum floors</label>
  <label class="check"><input type="checkbox" data-task="Laundry"> Sort laundry and towels</label>
  <label class="check"><input type="checkbox" data-task="Bins"> Empty household bins</label>
  <label class="check"><input type="checkbox" data-task="Fridge check"> Check leftovers and fridge dates</label>
  <label class="check"><input type="checkbox" data-task="Dusting"> Dust frequently used surfaces</label>
 </div>
 <p id="clean-progress" class="result" aria-live="polite">0 of 8 tasks complete</p>
 <button id="clean-reset" type="button">Reset checklist</button>
 <p class="small">Follow product labels, ventilate appropriately and never mix cleaning products. Keep chemicals away from children and pets.</p>
</div>
<script>
(function(){
 var key='pkl-cleaning-checklist-v1', boxes=[].slice.call(document.querySelectorAll('#clean-list input')), progress=document.getElementById('clean-progress');
 function update(){var n=boxes.filter(function(b){return b.checked;}).length;progress.textContent=n+' of '+boxes.length+' tasks complete';try{localStorage.setItem(key,JSON.stringify(boxes.map(function(b){return b.checked;})));}catch(e){}}
 try{var saved=JSON.parse(localStorage.getItem(key)||'null');if(Array.isArray(saved)){boxes.forEach(function(b,i){b.checked=!!saved[i];});}}catch(e){}
 boxes.forEach(function(b){b.addEventListener('change',update);});document.getElementById('clean-reset').addEventListener('click',function(){boxes.forEach(function(b){b.checked=false;});update();});update();
})();
</script>
"""

TOOLS.extend([
 {"slug":"recipe-serving-scaler","title":"Recipe serving and ingredient scaler","desc":"Scale your ingredient list for a different number of people without losing the original quantities.","html":MEAL_PLANNER_HTML},
 {"slug":"weekly-cleaning-checklist","title":"Weekly home cleaning checklist","desc":"A simple reusable household checklist for kitchen, bathroom, laundry and everyday upkeep. Progress is stored locally in this browser.","html":CLEANING_PLANNER_HTML},
])
