document.addEventListener('DOMContentLoaded', () => {
  // Highlight active menu item based on current URL
  const currentPath = window.location.pathname;
  const navItems = document.querySelectorAll('.nav-item');
  
  navItems.forEach(item => {
    const href = item.getAttribute('href');
    if (currentPath.includes(href) || (currentPath.endsWith('/') && href === 'index.html')) {
      // Remove active class from all
      navItems.forEach(n => n.classList.remove('active'));
      // Add to current
      item.classList.add('active');
    }
  });

  // Example interaction for subnet search (in subredes.html)
  const searchInput = document.getElementById('subnet-search');
  if (searchInput) {
    searchInput.addEventListener('input', (e) => {
      const term = e.target.value.toLowerCase();
      const cards = document.querySelectorAll('.subnet-card-mini');
      
      cards.forEach(card => {
        const title = card.querySelector('h3').textContent.toLowerCase();
        const ip = card.querySelector('p').textContent.toLowerCase();
        
        if (title.includes(term) || ip.includes(term)) {
          card.style.display = 'block';
        } else {
          card.style.display = 'none';
        }
      });
    });
  }
});
