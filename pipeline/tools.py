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
 function esc(s){return s.replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
 function scale(line){
   var m=line.match(/^\\s*(\\d+(?:\\.\\d+)?|\\d+\\s*\\/\\s*\\d+)\\s*(.*)$/);
   if(!m)return esc(line)+' <span class="small">(quantity not recognised — adjust manually)</span>';
   var raw=m[1].replace(/\\s/g,''),parts=raw.split('/'),amount=parts.length===2?(+parts[0]/+parts[1]):+raw;
   if(!Number.isFinite(amount))return esc(line);
   return (amount*factor).toFixed(2).replace(/\\.?0+$/,'')+' '+esc(m[2]);
 }
 out.innerHTML='<strong>Scaled for '+target+' people (×'+factor.toFixed(2)+')</strong><ul>'+lines.map(function(line){return '<li>'+scale(line)+'</li>';}).join('')+'</ul><p class="small">Leading numeric quantities and simple fractions are scaled. Adjust salt, spices and unrecognised quantities to taste; review cooking instructions separately.</p>';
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


ROOM_PLANNER_HTML = """
<div class="calc">
 <p>Check whether key furniture pieces fit within your room's measured floor area. This is a simple footprint check, not a construction drawing.</p>
 <div class="row"><div><label for="room-l">Room length (ft)</label><input id="room-l" type="number" min="0.1" step="0.1" value="16"></div><div><label for="room-w">Room width (ft)</label><input id="room-w" type="number" min="0.1" step="0.1" value="14"></div></div>
 <div class="row"><div><label for="furn-l">Furniture length (ft)</label><input id="furn-l" type="number" min="0.1" step="0.1" value="8"></div><div><label for="furn-w">Furniture depth (ft)</label><input id="furn-w" type="number" min="0.1" step="0.1" value="2"></div></div>
 <button id="room-check" type="button">Check footprint</button><div class="result" id="room-result" aria-live="polite"></div>
 <p class="small">Allow circulation and door/window clearance. Measure the actual item, skirting, door swing and passage before buying.</p>
</div>
<script>
(function(){document.getElementById('room-check').addEventListener('click',function(){
 var rl=+document.getElementById('room-l').value,rw=+document.getElementById('room-w').value,fl=+document.getElementById('furn-l').value,fw=+document.getElementById('furn-w').value,o=document.getElementById('room-result');
 if(!(rl>0&&rw>0&&fl>0&&fw>0)){o.textContent='Enter positive room and furniture measurements.';return;}
 var room=rl*rw,item=fl*fw,ratio=item/room*100;
 o.innerHTML='<strong>Room area: '+room.toFixed(1)+' sq ft</strong><br>Furniture footprint: '+item.toFixed(1)+' sq ft ('+ratio.toFixed(1)+'% of floor area).<br>Remaining floor area by simple subtraction: '+(room-item).toFixed(1)+' sq ft.';
 if(fl>rl||fw>rw){o.innerHTML+='<p><strong>Warning:</strong> One orientation does not fit. Check the rotated orientation and real clearances.</p>';}
 else{o.innerHTML+='<p class="small">The footprint fits the room dimensions in at least one orientation; this does not guarantee a usable layout.</p>';}
});})();
</script>
"""

PAINT_PLANNER_HTML = """
<div class="calc">
 <p>Estimate paint quantity from measured wall area. Deduct large openings and use the coverage rate printed on your paint product.</p>
 <div class="row"><div><label for="wall-l">Total wall length (ft)</label><input id="wall-l" type="number" min="0" step="0.1" value="42"></div><div><label for="wall-h">Wall height (ft)</label><input id="wall-h" type="number" min="0" step="0.1" value="9"></div></div>
 <div class="row"><div><label for="open-area">Doors/windows area to deduct (sq ft)</label><input id="open-area" type="number" min="0" step="0.1" value="45"></div><div><label for="coats">Number of coats</label><input id="coats" type="number" min="1" step="1" value="2"></div></div>
 <div><label for="coverage">Product coverage (sq ft per litre per coat)</label><input id="coverage" type="number" min="1" step="1" value="100"></div>
 <button id="paint-calc" type="button">Estimate paint</button><div class="result" id="paint-result" aria-live="polite"></div>
 <p class="small">Actual coverage varies with surface, putty, primer, texture, application and product. Add a practical allowance and confirm with the paint manufacturer or contractor.</p>
</div>
<script>
(function(){document.getElementById('paint-calc').addEventListener('click',function(){
 var l=+document.getElementById('wall-l').value,h=+document.getElementById('wall-h').value,d=+document.getElementById('open-area').value,c=+document.getElementById('coats').value,r=+document.getElementById('coverage').value,o=document.getElementById('paint-result'),area=l*h-d;
 if(!(l>0&&h>0&&d>=0&&c>0&&r>0&&area>0)){o.textContent='Check measurements, openings, coats and product coverage.';return;}
 var litres=area*c/r;
 o.innerHTML='<strong>Paintable wall area: '+area.toFixed(1)+' sq ft</strong><br>Estimated paint: '+litres.toFixed(2)+' litres for '+c+' coat(s).';
});})();
</script>
"""

BUDGET_PLANNER_HTML = """
<div class="calc">
 <p>Enter your monthly household spending to compare it with take-home income. Values remain in this browser session only.</p>
 <div class="row"><div><label for="income">Monthly take-home income (₹)</label><input id="income" type="number" min="0" value="60000"></div><div><label for="housing">Rent / home EMI (₹)</label><input id="housing" type="number" min="0" value="10000"></div></div>
 <div class="row"><div><label for="food">Groceries and food (₹)</label><input id="food" type="number" min="0" value="10000"></div><div><label for="bills">Bills and utilities (₹)</label><input id="bills" type="number" min="0" value="4000"></div></div>
 <div class="row"><div><label for="transport">Transport (₹)</label><input id="transport" type="number" min="0" value="4000"></div><div><label for="emi">Other EMIs / debt (₹)</label><input id="emi" type="number" min="0" value="12000"></div></div>
 <div class="row"><div><label for="family">Family, health and childcare (₹)</label><input id="family" type="number" min="0" value="10000"></div><div><label for="other">Other spending and savings (₹)</label><input id="other" type="number" min="0" value="5000"></div></div>
 <button id="budget-calc" type="button">Calculate monthly balance</button><div class="result" id="budget-result" aria-live="polite"></div>
 <p class="small">A planning aid, not financial advice. Include irregular annual expenses separately so the monthly picture is realistic.</p>
</div>
<script>
(function(){document.getElementById('budget-calc').addEventListener('click',function(){
 var ids=['income','housing','food','bills','transport','emi','family','other'],v=ids.map(function(id){return +document.getElementById(id).value;}),o=document.getElementById('budget-result');
 if(v.some(function(n){return !Number.isFinite(n)||n<0;})){o.textContent='Enter valid non-negative amounts.';return;}
 var spent=v.slice(1).reduce(function(a,b){return a+b;},0),balance=v[0]-spent,fmt=function(n){return '₹'+Math.round(n).toLocaleString('en-IN');};
 o.innerHTML='<strong>Monthly income: '+fmt(v[0])+'</strong><br>Planned outgoings: '+fmt(spent)+'<br><strong>Balance: '+fmt(balance)+'</strong><p class="small">'+(balance<0?'Your planned spending is above income. Review flexible costs and debt commitments.':balance===0?'Your budget is fully allocated. There is no unallocated buffer.':'This is your unallocated amount before irregular expenses.')+'</p>';
});})();
</script>
"""

PANTRY_TRACKER_HTML = """
<div class="calc">
 <p>Add pantry items and use the date field to keep track of best-before or use-by dates. Data is stored only in this browser on this device.</p>
 <div class="row"><div><label for="pantry-name">Item</label><input id="pantry-name" type="text" maxlength="60" placeholder="e.g. rice"></div><div><label for="pantry-date">Date to check</label><input id="pantry-date" type="date"></div></div>
 <button id="pantry-add" type="button">Add pantry item</button>
 <div id="pantry-items" class="result" aria-live="polite">No items added yet.</div>
 <button id="pantry-clear" type="button">Clear pantry list</button>
 <p class="small">Use the manufacturer's storage instructions. Do not rely on this list to determine whether food is safe; inspect packaging and follow food-safety guidance.</p>
</div>
<script>
(function(){
 var key='pkl-pantry-v1',items=[];
 try{var old=JSON.parse(localStorage.getItem(key)||'[]');if(Array.isArray(old))items=old.filter(function(x){return x&&typeof x.name==='string'&&typeof x.date==='string';});}catch(e){}
 var root=document.getElementById('pantry-items');
 function save(){try{localStorage.setItem(key,JSON.stringify(items));}catch(e){}render();}
 function render(){if(!items.length){root.textContent='No items added yet.';return;}
 root.innerHTML='<ul>'+items.map(function(x,i){var safe=x.name.replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});return '<li>'+safe+' — check date: '+x.date+' <button type="button" data-remove="'+i+'" style="margin:4px">Remove</button></li>';}).join('')+'</ul>';
 [].slice.call(root.querySelectorAll('[data-remove]')).forEach(function(b){b.addEventListener('click',function(){items.splice(+b.getAttribute('data-remove'),1);save();});});
 }
 document.getElementById('pantry-add').addEventListener('click',function(){var name=document.getElementById('pantry-name').value.trim(),date=document.getElementById('pantry-date').value;if(!name||!date){root.textContent='Enter an item name and a date.';return;}items.push({name:name,date:date});document.getElementById('pantry-name').value='';save();});
 document.getElementById('pantry-clear').addEventListener('click',function(){items=[];save();});render();
})();
</script>
"""

TOOLS.extend([
 {"slug":"room-furniture-footprint","title":"Room and furniture footprint planner","desc":"Compare a furniture footprint with room measurements before planning a layout or buying an item.","html":ROOM_PLANNER_HTML},
 {"slug":"wall-paint-estimator","title":"Wall paint quantity estimator","desc":"Estimate paint volume from measured wall area, openings, coats and the product's stated coverage.","html":PAINT_PLANNER_HTML},
 {"slug":"monthly-household-budget","title":"Monthly household budget planner","desc":"Compare monthly take-home income with home, food, bills, transport, EMIs and family spending.","html":BUDGET_PLANNER_HTML},
 {"slug":"pantry-inventory-tracker","title":"Pantry inventory and date tracker","desc":"Keep a simple on-device list of pantry items and dates to check.","html":PANTRY_TRACKER_HTML},
])
