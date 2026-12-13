
document.addEventListener("DOMContentLoaded", function () {

    // Automatically hide messages after 4 seconds
    const messages = document.querySelectorAll(".message");

    messages.forEach(function(message) {
        setTimeout(function() {
            message.style.transition = "opacity 0.5s";
            message.style.opacity = "0";

            setTimeout(function() {
                message.remove();
            }, 500);

        }, 4000);
    });

    // Confirm before returning a book
    const returnForms = document.querySelectorAll(
        'form[action*="/return/"]'
    );

    returnForms.forEach(function(form) {
        form.addEventListener("submit", function(event) {
            const confirmed = confirm(
                "Are you sure you want to return this book?"
            );

            if (!confirmed) {
                event.preventDefault();
            }
        });
    });

});
