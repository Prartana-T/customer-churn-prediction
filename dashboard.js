// =========================
// Loader
// =========================
function showLoader() {
    document.getElementById("loader").style.display = "flex";
}

// =========================
// Counter animation
// =========================
function animateValue(id, start, end, duration) {
    let obj = document.getElementById(id);
    let range = end - start;
    let startTime = null;

    function step(timestamp) {
        if (!startTime) startTime = timestamp;
        let progress = Math.min((timestamp - startTime) / duration, 1);
        obj.innerHTML = Math.floor(progress * range + start);
        if (progress < 1) window.requestAnimationFrame(step);
    }
    window.requestAnimationFrame(step);
}

// =========================
// ON LOAD
// =========================
window.onload = function () {

    // Hide graphs initially
    document.getElementById("graphsSection").style.display = "none";

    // Fetch results
    fetch("/results")
        .then(res => {
            if (!res.ok) throw new Error("No results yet");
            return res.json();
        })
        .then(data => {
            if (data.length === 0) return;

            document.getElementById("graphsSection").style.display = "block";

            let total = data.length;
            let churnYes = data.filter(d => d.churn_prediction === "Yes").length;
            let churnNo = total - churnYes;

            animateValue("totalUsers", 0, total, 1000);
            animateValue("churnYes", 0, churnYes, 1000);
            animateValue("churnNo", 0, churnNo, 1000);
        })
        .catch(() => console.log("No uploaded data yet"));

    // Fetch top 10% high‑risk
    fetch("/top-risk")
        .then(res => {
            if (!res.ok) throw new Error("Top-risk not ready");
            return res.json();
        })
        .then(data => {
            let table = document.getElementById("topRiskTable");
            table.innerHTML = "";

            data.forEach(row => {
                table.innerHTML += `
                    <tr>
                        <td>${row.plan_type}</td>
                        <td>${row.churn_risk.toFixed(2)}</td>
                        <td>${row.churn_prediction}</td>
                        <td>${row.churn_reason}</td>
                    </tr>
                `;
            });
        })
        .catch(() => console.log("Top‑10% not ready"));
};
