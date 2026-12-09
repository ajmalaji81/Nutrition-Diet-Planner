function calculate({ sex, age, height, weight, activity, goal }) {
  const bmr = 10 * weight + 6.25 * height - 5 * age + (sex === 'male' ? 5 : -161);
  const tdee = bmr * activity;
  const calories = Math.round(tdee + goal);
  return {
    bmr: Math.round(bmr),
    tdee: Math.round(tdee),
    calories,
    protein: Math.round((calories * 0.3) / 4),
    carbs: Math.round((calories * 0.4) / 4),
    fat: Math.round((calories * 0.3) / 9),
  };
}

document.getElementById('form').addEventListener('submit', (e) => {
  e.preventDefault();
  const v = (id) => document.getElementById(id).value;
  const r = calculate({
    sex: v('sex'), age: +v('age'), height: +v('height'),
    weight: +v('weight'), activity: +v('activity'), goal: +v('goal'),
  });
  const out = document.getElementById('result');
  out.hidden = false;
  out.innerHTML = `<h2>${r.calories} kcal/day</h2>
    <p>BMR ${r.bmr} · TDEE ${r.tdee}</p>
    <ul><li>Protein: ${r.protein} g</li><li>Carbs: ${r.carbs} g</li><li>Fat: ${r.fat} g</li></ul>`;
});
