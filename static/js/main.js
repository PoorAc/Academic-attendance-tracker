// Common JavaScript functions

function showLoading() {
    // Show loading indicator
    $('#loading').show();
}

function hideLoading() {
    // Hide loading indicator
    $('#loading').hide();
}

// Auto-hide alerts after 5 seconds
$(document).ready(function() {
    setTimeout(function() {
        $('.alert').fadeOut('slow');
    }, 5000);
    
    // Enable tooltips
    $('[data-bs-toggle="tooltip"]').tooltip();
});