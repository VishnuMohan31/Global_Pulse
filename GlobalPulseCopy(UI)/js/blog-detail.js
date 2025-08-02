// Blog Detail Page JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Check if user is authenticated
    const userToken = localStorage.getItem('userToken');
    const userData = localStorage.getItem('userData');
    
    if (!userToken || !userData) {
        // Redirect to login if not authenticated
        showMessage('Please log in to access this page', 'error');
        setTimeout(() => {
            window.location.href = 'index.html';
        }, 1500);
        return;
    }
    
    // Get blog ID from URL parameters
    const urlParams = new URLSearchParams(window.location.search);
    const blogId = urlParams.get('id') || 'default';
    
    // Initialize blog detail page
    initializeBlogDetail(blogId);
    
    // Add event listeners
    addEventListeners();
});

function initializeBlogDetail(blogId) {
    // This function will be used for API integration later
    // For now, we'll just log the blog ID
    console.log('Loading blog with ID:', blogId);
    
    // You can add API calls here later to populate the content
    // Example structure for future API integration:
    /*
    fetch(`/api/blogs/${blogId}`)
        .then(response => response.json())
        .then(data => {
            populateBlogContent(data);
        })
        .catch(error => {
            console.error('Error loading blog:', error);
            showErrorMessage();
        });
    */
}

function populateBlogContent(blogData) {
    // This function will populate the blog content when API is integrated
    // Example implementation for future use:
    /*
    document.getElementById('blog-title').textContent = blogData.title;
    document.getElementById('blog-date').textContent = formatDate(blogData.publishDate);
    document.getElementById('blog-author').textContent = blogData.author.name;
    document.getElementById('blog-read-time').textContent = `${blogData.readTime} min read`;
    document.getElementById('blog-content').innerHTML = blogData.content;
    document.getElementById('author-name').textContent = blogData.author.name;
    document.getElementById('author-bio').textContent = blogData.author.bio;
    document.getElementById('views-count').textContent = blogData.views;
    document.getElementById('likes-count').textContent = blogData.likes;
    document.getElementById('shares-count').textContent = blogData.shares;
    
    // Populate tags
    const tagsContainer = document.getElementById('blog-tags');
    tagsContainer.innerHTML = '';
    blogData.tags.forEach(tag => {
        const tagElement = document.createElement('span');
        tagElement.className = 'blog-tag';
        tagElement.textContent = tag;
        tagsContainer.appendChild(tagElement);
    });
    */
}

function addEventListeners() {
    // Back to Dashboard button functionality
    const backButton = document.querySelector('.back-button');
    if (backButton) {
        backButton.addEventListener('click', function(e) {
            // Ensure it navigates to dashboard
            window.location.href = 'dashboard.html';
        });
    }
    
    // Like button functionality
    const likeBtn = document.querySelector('.like-btn');
    if (likeBtn) {
        likeBtn.addEventListener('click', function() {
            // Add like functionality here when API is ready
            console.log('Like button clicked');
            this.classList.toggle('liked');
        });
    }
    
    // Share button functionality
    const shareBtn = document.querySelector('.share-btn');
    if (shareBtn) {
        shareBtn.addEventListener('click', function() {
            // Add share functionality here
            console.log('Share button clicked');
            if (navigator.share) {
                navigator.share({
                    title: document.getElementById('blog-title').textContent,
                    url: window.location.href
                });
            } else {
                // Fallback for browsers that don't support Web Share API
                copyToClipboard(window.location.href);
                showMessage('Link copied to clipboard!', 'success');
            }
        });
    }
    
    // Bookmark button functionality
    const bookmarkBtn = document.querySelector('.bookmark-btn');
    if (bookmarkBtn) {
        bookmarkBtn.addEventListener('click', function() {
            // Add bookmark functionality here when API is ready
            console.log('Bookmark button clicked');
            this.classList.toggle('bookmarked');
        });
    }
    
    // Follow button functionality
    const followBtn = document.querySelector('.follow-btn');
    if (followBtn) {
        followBtn.addEventListener('click', function() {
            // Add follow functionality here when API is ready
            console.log('Follow button clicked');
            const isFollowing = this.classList.contains('following');
            
            if (isFollowing) {
                this.innerHTML = '<i class="fas fa-plus"></i><span>Follow</span>';
                this.classList.remove('following');
            } else {
                this.innerHTML = '<i class="fas fa-check"></i><span>Following</span>';
                this.classList.add('following');
            }
        });
    }
}

function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(function() {
        console.log('Text copied to clipboard');
    }).catch(function(err) {
        console.error('Could not copy text: ', err);
    });
}

function showMessage(message, type = 'info') {
    // Create message element
    const messageEl = document.createElement('div');
    messageEl.className = `message message-${type}`;
    messageEl.textContent = message;
    
    // Add to page
    document.body.appendChild(messageEl);
    
    // Remove after 3 seconds
    setTimeout(() => {
        if (messageEl.parentNode) {
            messageEl.parentNode.removeChild(messageEl);
        }
    }, 3000);
}

function formatDate(dateString) {
    // Utility function to format dates
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

function showErrorMessage() {
    // Show error message if blog fails to load
    const contentArea = document.getElementById('blog-content');
    if (contentArea) {
        contentArea.innerHTML = `
            <div class="error-placeholder">
                <i class="fas fa-exclamation-triangle"></i>
                <h3>Unable to load blog content</h3>
                <p>Please try again later or return to the dashboard.</p>
                <a href="dashboard.html" class="btn-primary">Back to Dashboard</a>
            </div>
        `;
    }
}