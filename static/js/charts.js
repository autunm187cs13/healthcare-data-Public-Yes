window.onload = function(){

fetch('/api/disease-data')
.then(res => res.json())
.then(data => {
    new Chart(document.getElementById('diseaseChart'), {
        type: 'pie',
        data: {
            labels: Object.keys(data),
            datasets: [{
                data: Object.values(data)
            }]
        }
    });
});

fetch('/api/monthly-admissions')
.then(res => res.json())
.then(data => {
    new Chart(document.getElementById('monthlyChart'), {
        type: 'bar',
        data: {
            labels: Object.keys(data),
            datasets: [{
                label: "Monthly Admissions",
                data: Object.values(data)
            }]
        }
    });
});

}