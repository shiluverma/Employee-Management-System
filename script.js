
document.getElementById("loginForm")
.addEventListener("submit", function(event) {

    event.preventDefault();

    const email = document.getElementById("email").value;
    const role = document.getElementById("role").value;

    alert("Login page working! Role: " + role);
});
