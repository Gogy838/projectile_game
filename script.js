const canvas = document.getElementById("rocketCanvas");
const ctx = canvas.getContext("2d");
const launchBtn = document.getElementById("launchBtn");

launchBtn.addEventListener("click", () => {
    const speed = parseFloat(document.getElementById("speed").value);
    const angle = parseFloat(document.getElementById("angle").value);

    fetch("/calculate", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({speed, angle})
    })
    .then(response => response.json())
    .then(data => {
        if(data.error) {
            alert(data.error);
            return;
        }
        animateRocket(data.x, data.y);
        document.getElementById("maxHeight").innerText = "Max Height: " + data.H.toFixed(2) + " m";
        document.getElementById("range").innerText = "Range: " + data.R.toFixed(2) + " m";
    });
});

function animateRocket(xData, yData) {
    let i = 0;
    const scaleX = 700 / Math.max(...xData);
    const scaleY = 350 / Math.max(...yData);
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    function draw() {
        if(i >= xData.length) return;

        ctx.clearRect(0, 0, canvas.width, canvas.height);

        // Draw rocket as red circle
        ctx.beginPath();
        const cx = 50 + xData[i]*scaleX;
        const cy = canvas.height - 50 - yData[i]*scaleY;
        ctx.arc(cx, cy, 15, 0, 2*Math.PI);
        ctx.fillStyle = "red";
        ctx.fill();
        ctx.closePath();

        // Draw trajectory so far
        ctx.beginPath();
        ctx.moveTo(50, canvas.height - 50);
        for(let j=0;j<=i;j++){
            ctx.lineTo(50 + xData[j]*scaleX, canvas.height - 50 - yData[j]*scaleY);
        }
        ctx.strokeStyle = "orange";
        ctx.lineWidth = 3;
        ctx.stroke();
        ctx.closePath();

        i++;
        requestAnimationFrame(draw);
    }

    draw();
}
