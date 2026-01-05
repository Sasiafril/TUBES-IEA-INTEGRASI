// GraphQL Gateway URL
const GRAPHQL_URL = 'http://localhost:8000/graphql';
const GATEWAY_HEALTH_URL = 'http://localhost:8000/health';

// Pagination
let currentPage = 1;
const itemsPerPage = 12;
let allBooks = [];
let filteredBooks = [];
let currentUser = null;

// Initialize
window.addEventListener('load', async () => {
    await testConnection();
    checkAuth();
    loadBooks();
});

// ========== AUTHENTICATION ==========

function checkAuth() {
    try {
        const savedUser = localStorage.getItem('currentUser');
        if (savedUser) {
            const parsed = JSON.parse(savedUser);
            // Validate that user has required fields
            if (parsed && (parsed.memberId || parsed.member_id)) {
                currentUser = parsed;
                updateUserUI();
            } else {
                // Invalid user data, clear it
                localStorage.removeItem('currentUser');
                currentUser = null;
            }
        }
    } catch (error) {
        console.error('Error checking auth:', error);
        localStorage.removeItem('currentUser');
        currentUser = null;
    }
}

function updateUserUI() {
    const userInfo = document.getElementById('user-info');
    const authBtn = document.getElementById('auth-btn');
    
    const isAdmin = currentUser && (currentUser.role === 'admin' || currentUser.role === 'ADMIN');

    // show/hide admin-only menu items
    const adminTabs = document.querySelectorAll('.menu-item[data-tab="books"], .menu-item[data-tab="members"]');
    adminTabs.forEach(el => el.style.display = isAdmin ? 'flex' : 'none');

    if (currentUser && currentUser.memberId) {
        userInfo.style.display = 'flex';
        const memberId = currentUser.memberId || currentUser.member_id || 'N/A';
        const name = currentUser.name || 'User';
        const roleLabel = (currentUser.role && currentUser.role.toLowerCase() === 'admin') ? ' — Admin' : '';
        document.getElementById('user-name').textContent = `👤 ${name} (${memberId})${roleLabel}`;
        authBtn.style.display = 'none';
    } else {
        userInfo.style.display = 'none';
        authBtn.style.display = 'block';
    }

    // If non-admin is currently viewing an admin-only tab, switch to dashboard
    const activeMenu = document.querySelector('.menu-item.active');
    if (activeMenu && !isAdmin && (activeMenu.dataset.tab === 'books' || activeMenu.dataset.tab === 'members')) {
        showTab('dashboard');
    }
}

function openAuthModal() {
    const modal = document.getElementById('auth-modal');
    if (!modal) return;
    modal.style.display = 'block';
    // trigger CSS transition
    setTimeout(() => modal.classList.add('show'), 10);

    // ensure default tab is signin
    const firstBtn = document.querySelector('.auth-tab-btn');
    if (firstBtn) showAuthTab('signin', firstBtn);
}

function closeAuthModal() {
    const modal = document.getElementById('auth-modal');
    if (!modal) return;
    modal.classList.remove('show');
    // hide after transition
    setTimeout(() => { modal.style.display = 'none'; }, 220);
}

function showAuthTab(tab, el) {
    document.querySelectorAll('.auth-form').forEach(f => f.classList.remove('active'));
    document.querySelectorAll('.auth-tab-btn').forEach(b => b.classList.remove('active'));
    
    document.getElementById(`${tab}-form`).classList.add('active');
    if (el && el.classList) el.classList.add('active');
}

function clearErrors(formSelector) {
    const ids = document.querySelectorAll(`#${formSelector} .field-error`);
    ids.forEach(el => el.textContent = '');
}

function validateSignUpForm() {
    let ok = true;
    clearErrors('signup-form-element');
    const memberId = document.getElementById('signup-member-id').value.trim();
    const name = document.getElementById('signup-name').value.trim();
    const email = document.getElementById('signup-email').value.trim();
    const phone = document.getElementById('signup-phone').value.trim();

    if (!memberId) {
        document.getElementById('signup-member-id-error').textContent = 'ID anggota harus diisi';
        ok = false;
    } else if (!/^\w[\w\d\-\_]{2,}$/.test(memberId)) {
        document.getElementById('signup-member-id-error').textContent = 'ID tidak valid (min 3 karakter)';
        ok = false;
    }

    if (!name) {
        document.getElementById('signup-name-error').textContent = 'Nama harus diisi';
        ok = false;
    }

    if (!email) {
        document.getElementById('signup-email-error').textContent = 'Email harus diisi';
        ok = false;
    } else if (!/^\S+@\S+\.\S+$/.test(email)) {
        document.getElementById('signup-email-error').textContent = 'Format email tidak valid';
        ok = false;
    }

    // simple phone validation
    if (phone && !/^\+?[0-9\s\-]{6,}$/.test(phone)) {
        document.getElementById('signup-phone-error').textContent = 'No. telepon tidak valid';
        ok = false;
    }

    // password validation
    const password = document.getElementById('signup-password').value.trim();
    const confirm = document.getElementById('signup-password-confirm').value.trim();
    if (!password || password.length < 6) {
        document.getElementById('signup-password-error').textContent = 'Password minimal 6 karakter';
        ok = false;
    }
    if (password !== confirm) {
        document.getElementById('signup-password-confirm-error').textContent = 'Password konfirmasi tidak cocok';
        ok = false;
    }

    return ok;
}

async function handleSignUp(e) {
    e.preventDefault();
    const btn = e.target.querySelector('.btn-submit');
    if (!validateSignUpForm()) return;
    if (btn) { btn.disabled = true; btn.setAttribute('data-loading','true'); btn.querySelector('.btn-text').textContent = 'Mendaftar...'; }
    
    const memberInput = {
        memberId: document.getElementById('signup-member-id').value.trim(),
        name: document.getElementById('signup-name').value.trim(),
        email: document.getElementById('signup-email').value.trim(),
        password: document.getElementById('signup-password').value.trim(),
        phone: document.getElementById('signup-phone').value.trim() || null,
        address: null
    };

    try {
        const mutation = `
            mutation CreateMember($memberInput: MemberInput!) {
                createMember(memberInput: $memberInput) {
                    id
                    memberId
                    name
                    email
                }
            }
        `;

        const result = await graphqlQuery(mutation, { memberInput });
        
        if (!result || !result.createMember) {
            throw new Error('Gagal membuat anggota. Response tidak valid.');
        }
        
        const member = result.createMember;
        // Handle both camelCase and snake_case
        if (!member.memberId && !member.member_id) {
            throw new Error('Gagal membuat anggota. ID anggota tidak ditemukan dalam response.');
        }
        
        currentUser = {
            memberId: member.memberId || member.member_id,
            name: member.name || '',
            email: member.email || '',
            role: (member.role || 'member')
        };
        
        localStorage.setItem('currentUser', JSON.stringify(currentUser));
        updateUserUI();
        closeAuthModal();
        showMessage('dashboard-message', 'Berhasil mendaftar! Selamat datang!', 'success');
        await loadBooks();
    } catch (error) {
        // Clear previous errors
        const memberIdError = document.getElementById('signup-member-id-error');
        const emailError = document.getElementById('signup-email-error');
        if (memberIdError) memberIdError.textContent = '';
        if (emailError) emailError.textContent = '';
        
        // show server error near relevant field if message contains keyword
        const msg = error.message || '';
        const msgLower = msg.toLowerCase();
        
        if (msgLower.includes('id anggota') || msgLower.includes('member_id') || msgLower.includes('duplicate entry') && msgLower.includes('member')) {
            if (memberIdError) {
                memberIdError.textContent = msg;
            } else {
                showMessage('dashboard-message', `Error: ${msg}`, 'error');
            }
        } else if (msgLower.includes('email') || (msgLower.includes('duplicate entry') && msgLower.includes('email'))) {
            if (emailError) {
                emailError.textContent = msg;
            } else {
                showMessage('dashboard-message', `Error: ${msg}`, 'error');
            }
        } else {
            showMessage('dashboard-message', `Error: ${msg}`, 'error');
        }
    } finally {
        if (btn) { btn.disabled = false; btn.removeAttribute('data-loading'); btn.querySelector('.btn-text').textContent = 'Daftar'; }
    }
} 

function validateSignInForm() {
    clearErrors('signin-form-element');
    const memberId = document.getElementById('signin-member-id').value.trim();
    const password = document.getElementById('signin-password').value.trim();
    let ok = true;
    if (!memberId) {
        document.getElementById('signin-member-id-error').textContent = 'ID anggota harus diisi';
        ok = false;
    }
    if (!password) {
        document.getElementById('signin-password-error').textContent = 'Password harus diisi';
        ok = false;
    }
    return ok;
}

async function handleSignIn(e) {
    e.preventDefault();
    if (!validateSignInForm()) return;
    const btn = e.target.querySelector('.btn-submit');
    if (btn) { btn.disabled = true; btn.setAttribute('data-loading','true'); btn.querySelector('.btn-text').textContent = 'Masuk...'; }
    
    const memberId = document.getElementById('signin-member-id').value.trim();
    const password = document.getElementById('signin-password').value.trim();
    
    try {
        const query = `
            mutation SignIn($memberId: String!, $password: String!) {
                signIn(memberId: $memberId, password: $password) {
                    id
                    memberId
                    name
                    email
                    role
                }
            }
        `;

        const result = await graphqlQuery(query, { memberId, password });
        
        if (!result || !result.signIn) {
            throw new Error('ID Anggota atau password salah');
        }
        
        const member = result.signIn;
        // Handle both camelCase and snake_case
        if (!member.memberId && !member.member_id) {
            throw new Error('Data anggota tidak valid');
        }
        
        currentUser = {
            memberId: member.memberId || member.member_id,
            name: member.name || '',
            email: member.email || '',
            role: (member.role || 'member')
        };
        
        localStorage.setItem('currentUser', JSON.stringify(currentUser));
        updateUserUI();
        closeAuthModal();
        showMessage('dashboard-message', `Selamat datang, ${currentUser.name}!`, 'success');
        await loadBooks();
    } catch (error) {
        const msg = (error.message || '').toLowerCase();
        if (msg.includes('password') || msg.includes('salah') || msg.includes('invalid')) {
            document.getElementById('signin-password-error').textContent = error.message || 'ID Anggota atau password salah';
        } else if (msg.includes('id')) {
            document.getElementById('signin-member-id-error').textContent = error.message || 'ID anggota tidak ditemukan';
        } else {
            showMessage('dashboard-message', `Error: ${error.message}`, 'error');
        }
    } finally {
        if (btn) { btn.disabled = false; btn.removeAttribute('data-loading'); btn.querySelector('.btn-text').textContent = 'Masuk'; }
    }
}

function handleSignOut() {
    currentUser = null;
    localStorage.removeItem('currentUser');
    updateUserUI();
    showMessage('dashboard-message', 'Anda telah keluar', 'success');
    loadBooks();
}

// ========== CONNECTION TEST ==========

async function testConnection() {
    try {
        const response = await fetch(GATEWAY_HEALTH_URL, {
            method: 'GET',
            headers: {'Content-Type': 'application/json'}
        });
        
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return true;
    } catch (error) {
        console.error('Backend tidak terhubung:', error);
        return false;
    }
}

// ========== GRAPHQL HELPER ==========

async function graphqlQuery(query, variables = {}, { timeout = 8000 } = {}) {
    const start = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
    const controller = new AbortController();
    const timerId = setTimeout(() => controller.abort(), timeout);

    try {
        console.log('GraphQL Request:', { query: query.substring(0, 100) + '...', variables, timeout });
        
        const response = await fetch(GRAPHQL_URL, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({query, variables}),
            signal: controller.signal
        });

        clearTimeout(timerId);
        const duration = Math.round(((typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now()) - start);
        console.log(`GraphQL Response received in ${duration}ms`);

        if (!response.ok) {
            const errorText = await response.text();
            console.error('HTTP Error Response:', errorText);
            throw new Error(`HTTP error! status: ${response.status} - ${errorText.substring(0, 200)}`);
        }

        const data = await response.json();
        console.log('GraphQL Response:', data);
        
        if (data.errors) {
            const errorMessages = data.errors.map(e => e.message || JSON.stringify(e)).join(', ');
            console.error('GraphQL Errors:', data.errors);
            throw new Error(errorMessages);
        }
        
        if (!data.data) {
            console.error('No data in response:', data);
            throw new Error('Response tidak memiliki data');
        }
        
        return data.data;
    } catch (error) {
        if (error.name === 'AbortError') {
            console.warn('GraphQL request aborted due to timeout');
            throw new Error('Request timed out — backend terlalu lambat');
        }
        console.error('GraphQL Error:', error);
        throw error;
    }
} 

// ========== MESSAGES ==========

function showMessage(elementId, message, type = 'success') {
    const messageEl = document.getElementById(elementId);
    if (!messageEl) return;
    
    messageEl.textContent = message;
    messageEl.className = `message ${type}`;
    messageEl.style.display = 'block';
    
    setTimeout(() => {
        messageEl.style.display = 'none';
    }, 5000);
}

// ===== Role management =====
async function setMemberRole(memberId, role) {
    try {
        const mutation = `
            mutation SetMemberRole($id: Int!, $role: String!) {
                setMemberRole(id: $id, role: $role) {
                    id
                    memberId
                    name
                    role
                }
            }
        `;
        const result = await graphqlQuery(mutation, { id: memberId, role });
        if (result && result.setMemberRole) {
            showMessage('members-message', `Role untuk ${result.setMemberRole.memberId} diubah menjadi ${result.setMemberRole.role}`, 'success');
            await loadMembers();
        } else {
            throw new Error('Gagal mengubah role');
        }
    } catch (error) {
        showMessage('members-message', `Error: ${error.message}`, 'error');
    }
}

// ===== Skeleton / Micro-UI helpers =====
function showSkeleton(count = 6) {
    const grid = document.getElementById('books-grid');
    if (!grid) return;
    const skeletonHtml = Array.from({length: count}).map(() => `
        <div class="book-card skeleton-card">
            <div class="book-cover skeleton skeleton-cover"></div>
            <div class="book-info">
                <div class="skeleton-line skeleton long"></div>
                <div class="skeleton-line skeleton medium"></div>
                <div class="skeleton-line skeleton short"></div>
                <div style="height:12px"></div>
                <div class="skeleton-line skeleton long"></div>
                <div style="margin-top:10px; display:flex; gap:10px;">
                    <div class="skeleton-line skeleton medium"></div>
                    <div class="skeleton-line skeleton short"></div>
                </div>
            </div>
        </div>
    `).join('');
    grid.innerHTML = skeletonHtml;
}

function hideSkeleton() {
    // no-op: renderBooks will replace the content when data arrives
}

// utility to reveal cards with stagger
function revealCardsStagger() {
    const cards = Array.from(document.querySelectorAll('.book-card'));
    cards.forEach((c, i) => {
        setTimeout(() => {
            c.classList.add('visible');
        }, i * 30);
    });
}

// ========== BOOKS ==========

async function loadBooks() {
    try {
        // show skeleton immediately
        showSkeleton(6);

        const query = `
            query {
                books {
                    id
                    isbn
                    title
                    author
                    publisher
                    year
                    totalCopies
                    availableCopies
                    description
                }
            }
        `;

        const data = await graphqlQuery(query);
        console.log('Books data received from GraphQL:', data);
        
        if (!data || !data.books) {
            console.error('No books data in response:', data);
            allBooks = [];
        } else {
            allBooks = Array.isArray(data.books) ? data.books : [];
            console.log(`Loaded ${allBooks.length} books:`, allBooks);
        }
        
        // Load user's borrowings if logged in
        if (currentUser && (currentUser.memberId || currentUser.member_id)) {
            await loadUserBorrowings();
        }
        
        // apply filters immediately (no artificial delay)
        // add a slow-response note if backend takes long (>1s)
        let slowNoteTimer = setTimeout(() => {
            const grid = document.getElementById('books-grid');
            if (grid && !document.getElementById('slow-note')) {
                grid.insertAdjacentHTML('afterbegin', '<div class="loading" id="slow-note">Backend responding slowly…</div>');
            }
        }, 1000);

        applyFilters();

        // clear slow note timer and remove note if present
        clearTimeout(slowNoteTimer);
        const slowNote = document.getElementById('slow-note');
        if (slowNote) slowNote.remove(); 
    } catch (error) {
        document.getElementById('books-grid').innerHTML = 
            `<div class="loading">Error: ${error.message}</div>`;
    }
}

let userBorrowings = [];
let userBorrowingMap = {}; // bookId -> borrowing object

async function loadUserBorrowings() {
    if (!currentUser) return;
    
    try {
        const query = `
            query GetBorrowings($memberId: String!) {
                borrowings(memberId: $memberId) {
                    id
                    borrowingId
                    bookId
                    memberId
                    borrowDate
                    dueDate
                    returnDate
                    status
                }
            }
        `;

        if (!currentUser || (!currentUser.memberId && !currentUser.member_id)) {
            console.warn('User not logged in, skipping borrowings load');
            userBorrowings = [];
            return;
        }
        
        const memberId = currentUser.memberId || currentUser.member_id;
        const data = await graphqlQuery(query, { memberId });
        userBorrowings = data.borrowings || [];
        
        // Create map for quick lookup
        userBorrowingMap = {};
        userBorrowings.forEach(borrowing => {
            const status = (borrowing.status || '').toLowerCase();
            const bookId = borrowing.bookId || borrowing.book_id;
            if (status === 'borrowed' && bookId !== undefined) {
                userBorrowingMap[bookId] = borrowing;
            }
        });
    } catch (error) {
        console.error('Error loading user borrowings:', error);
    }
}

function applyFilters() {
    const searchInput = document.getElementById('search-input');
    const filterSelect = document.getElementById('filter-select');

    // update members/books visibility based on role in case state changed
    updateUserUI();
    
    const searchTerm = searchInput?.value.toLowerCase().trim() || '';
    const filterValue = filterSelect?.value || 'all';
    
    console.log('Applying filters:', { searchTerm, filterValue, totalBooks: allBooks.length });
    
    filteredBooks = allBooks.filter(book => {
        if (!book || !book.id) {
            console.warn('Invalid book:', book);
            return false;
        }
        
        // Handle both camelCase and snake_case
        const availableCopies = book.availableCopies || book.available_copies || 0;
        const totalCopies = book.totalCopies || book.total_copies || 1;
        
        // Search filter
        const title = (book.title || '').toLowerCase();
        const author = (book.author || '').toLowerCase();
        const isbn = (book.isbn || '').toLowerCase();
        
        const matchesSearch = !searchTerm || 
            title.includes(searchTerm) ||
            author.includes(searchTerm) ||
            isbn.includes(searchTerm);
        
        if (!matchesSearch) return false;
        
        // Status filter
        if (filterValue === 'available') {
            return availableCopies > 0;
        } else if (filterValue === 'unavailable') {
            return availableCopies === 0;
        } else if (filterValue === 'my-books') {
            if (!currentUser) return false;
            return userBorrowingMap[book.id] !== undefined;
        }
        
        return true;
    });
    
    console.log('Filtered books result:', filteredBooks.length);
    currentPage = 1;
    renderBooks();
}

function handleSearch() {
    applyFilters();
}

function handleFilter() {
    applyFilters();
}

function renderBooks() {
    const grid = document.getElementById('books-grid');
    if (!grid) return;
    
    console.log('Rendering books:', {
        totalBooks: allBooks.length,
        filteredBooks: filteredBooks.length,
        currentPage: currentPage
    });
    
    const start = (currentPage - 1) * itemsPerPage;
    const end = start + itemsPerPage;
    const booksToShow = filteredBooks.slice(start, end);
    
    console.log('Books to show on page:', booksToShow.length, booksToShow);
    
    if (booksToShow.length === 0) {
        let message = 'Tidak ada buku ditemukan';
        if (allBooks.length === 0) {
            message = 'Belum ada buku terdaftar. Silakan tambah buku di tab "Manajemen Buku".';
        } else if (filteredBooks.length === 0 && allBooks.length > 0) {
            message = 'Tidak ada buku yang sesuai dengan filter. Coba ubah filter atau search.';
        }
        grid.innerHTML = `<div class="loading">${message}</div>`;
        document.getElementById('pagination').innerHTML = '';
        return;
    }
    
    grid.innerHTML = booksToShow.map(book => createBookCard(book)).join('');
    // reveal cards with a small staggered animation for pleasant feeling
    requestAnimationFrame(() => {
        revealCardsStagger();
        // initialize lazy image loader after cards are in DOM
        initLazyImages();
    });
    renderPagination();
}

function createBookCard(book) {
    console.log('Creating card for book:', book);
    // Handle both camelCase and snake_case
    const availableCopies = book.availableCopies || book.available_copies || 0;
    const totalCopies = book.totalCopies || book.total_copies || 1;
    
    const isAvailable = availableCopies > 0;
    const isBorrowed = userBorrowingMap[book.id] !== undefined;
    const borrowing = userBorrowingMap[book.id];
    
    // Calculate fine if overdue
    let fineInfo = '';
    if (isBorrowed && borrowing) {
        const dueDate = new Date(borrowing.dueDate);
        const today = new Date();
        const daysLate = Math.max(0, Math.floor((today - dueDate) / (1000 * 60 * 60 * 24)));
        
        if (daysLate > 0) {
            const fineAmount = daysLate * 5000; // Rp 5.000 per hari
            fineInfo = `
                <div class="book-fine">
                    ⚠️ Terlambat ${daysLate} hari | Denda: Rp ${fineAmount.toLocaleString('id-ID')}
                </div>
            `;
        }
    }
    
    // Cover image - lazy load with small SVG placeholder to avoid layout shift
    const coverImage = book.coverImage || '';
    const placeholder = 'data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="116" height="150" viewBox="0 0 116 150"><rect width="100%" height="100%" fill="%23E8F1FB"/><text x="50%" y="50%" dominant-baseline="middle" text-anchor="middle" fill="%23225691" font-size="28">📖</text></svg>';
    const coverDisplay = coverImage 
        ? `<img class="book-cover-img lazy-cover lazy-loading" loading="lazy" width="116" height="150" data-src="${coverImage}" src="${placeholder}" alt="${(book.title || '').replace(/"/g, '&quot;')}" onload="this.classList.remove('lazy-loading');this.classList.add('lazy-loaded')">`
        : `<div style="width:116px;height:150px;display:flex;align-items:center;justify-content:center;font-size:34px;color:var(--primary)">📖</div>`;
    
    // Status badge
    let statusClass = 'available';
    let statusText = `Tersedia: ${availableCopies} dari ${totalCopies}`;
    
    if (!isAvailable) {
        statusClass = 'unavailable';
        statusText = 'Tidak Tersedia';
    } else if (isBorrowed) {
        statusClass = 'borrowed';
        statusText = 'Sedang Dipinjam';
    }
    
    return `
        <div class="book-card" id="book-${book.id}">
            <div class="book-cover">${coverDisplay}</div>
            <div class="book-info">
                <div class="book-title">${book.title}</div>
                <div class="book-author">✍️ ${book.author}</div>
                <div class="book-details">
                    ${book.publisher ? `🏢 ${book.publisher}` : ''}
                    ${book.year ? ` | 📅 ${book.year}` : ''}
                </div>
                <div class="book-isbn">ISBN: ${book.isbn}</div>
                <div class="book-status ${statusClass}">${statusText}</div>
                ${fineInfo}

                <div class="book-extra">
                    <div>
                        <button class="read-more" onclick="openBookDetail(${book.id})">Read More</button>
                    </div>
                    <div>
                        <button class="share-btn" onclick="shareBook(${book.id})">🔗</button>
                    </div>
                </div>

                <div class="book-actions">
                    <button class="btn-borrow" 
                        onclick="openBorrowModal(${book.id})"
                        ${!isAvailable || isBorrowed ? 'disabled' : ''}>
                        📥 PINJAM
                    </button>
                    <button class="btn-return" 
                        onclick="openReturnModal(${book.id}, '${borrowing?.borrowingId || ''}')"
                        ${!isBorrowed ? 'disabled' : ''}>
                        📤 KEMBALI
                    </button>
                </div>
            </div>
        </div>
    `;
}

function initLazyImages() {
    const imgs = Array.from(document.querySelectorAll('img.lazy-cover'));
    if (!imgs.length) return;
    if ('IntersectionObserver' in window) {
        const io = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src || img.src;
                    img.classList.remove('lazy-loading');
                    img.classList.add('lazy-loaded');
                    observer.unobserve(img);
                }
            });
        }, { rootMargin: '200px 0px' });
        imgs.forEach(img => io.observe(img));
    } else {
        imgs.forEach(img => {
            img.src = img.dataset.src || img.src;
            img.classList.remove('lazy-loading');
            img.classList.add('lazy-loaded');
        });
    }
}

function renderPagination() {
    const totalPages = Math.ceil(filteredBooks.length / itemsPerPage);
    const pagination = document.getElementById('pagination');
    
    if (totalPages <= 1) {
        pagination.innerHTML = '';
        return;
    }
    
    let html = `
        <button onclick="goToPage(${currentPage - 1})" ${currentPage === 1 ? 'disabled' : ''}>
            ← Sebelumnya
        </button>
        <span class="pagination-info">
            Halaman ${currentPage} dari ${totalPages} (${filteredBooks.length} buku)
        </span>
        <button onclick="goToPage(${currentPage + 1})" ${currentPage === totalPages ? 'disabled' : ''}>
            Selanjutnya →
        </button>
    `;
    
    pagination.innerHTML = html;
}

function goToPage(page) {
    const totalPages = Math.ceil(filteredBooks.length / itemsPerPage);
    if (page < 1 || page > totalPages) return;
    currentPage = page;
    renderBooks();
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// ========== BORROW MODAL ==========

let currentBorrowBookId = null;

function openBorrowModal(bookId) {
    if (!currentUser) {
        showMessage('dashboard-message', 'Silakan masuk terlebih dahulu', 'error');
        openAuthModal();
        return;
    }
    
    currentBorrowBookId = bookId;
    const book = allBooks.find(b => b.id === bookId);
    
    if (!book) return;
    
    document.getElementById('borrow-book-info').innerHTML = `
        <div style="margin-bottom: 20px;">
            <strong>Judul:</strong> ${book.title}<br>
            <strong>Penulis:</strong> ${book.author}
        </div>
    `;
    
    if (!currentUser || (!currentUser.memberId && !currentUser.member_id)) {
        showMessage('dashboard-message', 'Silakan login terlebih dahulu untuk meminjam buku', 'error');
        openAuthModal();
        return;
    }
    
    const memberId = currentUser.memberId || currentUser.member_id || '';
    document.getElementById('borrow-modal-member-id').value = memberId;

    // Optional display-only borrower name
    const borrowerNameInput = document.getElementById('borrow-modal-member-name');
    if (borrowerNameInput) {
        borrowerNameInput.value = currentUser?.name || '';
    }

    // Default due date: +7 days (required)
    const dueDateInput = document.getElementById('borrow-modal-due-date');
    if (dueDateInput) {
        const today = new Date();
        const due = new Date(today.getFullYear(), today.getMonth(), today.getDate() + 7);
        // yyyy-mm-dd
        const yyyy = due.getFullYear();
        const mm = String(due.getMonth() + 1).padStart(2, '0');
        const dd = String(due.getDate()).padStart(2, '0');
        dueDateInput.value = `${yyyy}-${mm}-${dd}`;
    }
    const modal = document.getElementById('borrow-modal');
    if (modal) {
        modal.style.display = 'block';
        setTimeout(() => modal.classList.add('show'), 10);
    }
}

function closeBorrowModal() {
    const el = document.getElementById('borrow-modal');
    if (el) {
        el.classList.remove('show');
        setTimeout(() => { el.style.display = 'none'; }, 220);
    }
    currentBorrowBookId = null;
    const dueDateInput = document.getElementById('borrow-modal-due-date');
    if (dueDateInput) dueDateInput.value = '';
}

async function handleBorrowFromModal(e) {
    e.preventDefault();
    
    const memberId = document.getElementById('borrow-modal-member-id').value.trim();
    const dueDateStr = document.getElementById('borrow-modal-due-date')?.value?.trim();
    const bookId = currentBorrowBookId;
    
    if (!memberId) {
        showMessage('dashboard-message', 'ID Anggota tidak boleh kosong', 'error');
        return;
    }
    
    if (!bookId) {
        showMessage('dashboard-message', 'ID Buku tidak valid', 'error');
        return;
    }

    if (!dueDateStr) {
        showMessage('dashboard-message', 'Jatuh tempo wajib diisi', 'error');
        return;
    }
    
    try {
        console.log('Creating borrowing:', { bookId, memberId, dueDateStr });
        
        const mutation = `
            mutation CreateBorrowing($borrowingInput: BorrowingInput!) {
                createBorrowing(borrowingInput: $borrowingInput) {
                    id
                    borrowingId
                    bookId
                    memberId
                    dueDate
                }
            }
        `;

        // Convert YYYY-MM-DD to ISO string (end-of-day local -> ISO Z)
        const dueIso = new Date(`${dueDateStr}T23:59:59`).toISOString();

        const borrowingInput = {
            bookId: parseInt(bookId),
            memberId: memberId,
            dueDate: dueIso,
        };
        
        console.log('Sending borrowingInput:', borrowingInput);
        
        const result = await graphqlQuery(mutation, {
            borrowingInput: borrowingInput
        });
        
        console.log('Borrowing result:', result);
        
        if (!result) {
            throw new Error('Tidak ada response dari server');
        }
        
        if (result.errors) {
            const errorMsg = result.errors.map(e => e.message || e).join(', ');
            throw new Error(errorMsg);
        }
        
        if (!result.createBorrowing) {
            throw new Error('Gagal meminjam buku. Response tidak valid.');
        }
        
        const borrowing = result.createBorrowing;
        const borrowingId = borrowing.borrowingId || borrowing.borrowing_id || 'N/A';
        
        showMessage('dashboard-message', 
            `Buku berhasil dipinjam! ID: ${borrowingId}`, 
            'success');
        
        closeBorrowModal();
        await loadBooks(); // Reload to update status
    } catch (error) {
        console.error('Borrowing error:', error);
        const errorMsg = error.message || 'Terjadi kesalahan saat meminjam buku';
        showMessage('dashboard-message', `Error: ${errorMsg}`, 'error');
    }
}

// ========== RETURN MODAL ==========

let currentReturnBookId = null;
let currentReturnBorrowingId = null;

function openReturnModal(bookId, borrowingId) {
    if (!currentUser) {
        showMessage('dashboard-message', 'Silakan masuk terlebih dahulu', 'error');
        openAuthModal();
        return;
    }
    
    currentReturnBookId = bookId;
    currentReturnBorrowingId = borrowingId;
    
    const book = allBooks.find(b => b.id === bookId);
    // Try to find borrowing, but allow manual input if not found
    const borrowing = borrowingId ? userBorrowings.find(b => 
        (b.borrowingId || b.borrowing_id) === borrowingId
    ) : null;
    
    if (!book) return;
    
    // Display book info
    let bookInfoHtml = `
        <div style="margin-bottom: 20px;">
            <strong>Judul:</strong> ${book.title}<br>
            <strong>Penulis:</strong> ${book.author}
        </div>
    `;
    
    // If borrowing found, show additional info and calculate fine
    let fineHtml = '';
    if (borrowing) {
        // Handle both camelCase and snake_case
        const borrowDate = borrowing.borrowDate || borrowing.borrow_date;
        const dueDate = borrowing.dueDate || borrowing.due_date;
        
        if (borrowDate && dueDate) {
            const dueDateObj = new Date(dueDate);
            const today = new Date();
            const daysLate = Math.max(0, Math.floor((today - dueDateObj) / (1000 * 60 * 60 * 24)));
            const fineAmount = daysLate * 5000; // Rp 5.000 per hari
            
            bookInfoHtml += `
                <div style="margin-bottom: 20px;">
                    <strong>Tanggal Pinjam:</strong> ${new Date(borrowDate).toLocaleDateString('id-ID')}<br>
                    <strong>Jatuh Tempo:</strong> ${new Date(dueDate).toLocaleDateString('id-ID')}
                </div>
            `;
            
            if (daysLate > 0) {
                fineHtml = `
                    <div id="fine-info" class="fine-info" style="display: block;">
                        <div class="fine-warning">
                            <strong>⚠️ Keterlambatan Terdeteksi</strong>
                            <p id="fine-details">
                                Terlambat: ${daysLate} hari<br>
                                Denda: Rp ${fineAmount.toLocaleString('id-ID')}
                            </p>
                        </div>
                    </div>
                `;
            }
        }
    }
    
    document.getElementById('return-book-info').innerHTML = bookInfoHtml + fineHtml;
    
    // Set borrowing ID if provided, otherwise leave empty for manual input
    document.getElementById('return-modal-borrowing-id').value = borrowingId || '';
    const modal = document.getElementById('return-modal');
    if (modal) {
        modal.style.display = 'block';
        setTimeout(() => modal.classList.add('show'), 10);
    }
}

function closeReturnModal() {
    const el = document.getElementById('return-modal');
    if (el) {
        el.classList.remove('show');
        setTimeout(() => { el.style.display = 'none'; }, 220);
    }
    currentReturnBookId = null;
    currentReturnBorrowingId = null;
}

async function handleReturnFromModal(e) {
    e.preventDefault();
    
    const borrowingId = document.getElementById('return-modal-borrowing-id').value.trim();
    
    try {
        const mutation = `
            mutation CreateReturn($returnInput: ReturnInput!) {
                createReturn(returnInput: $returnInput) {
                    id
                    returnId
                    isLate
                    daysLate
                }
            }
        `;

        const result = await graphqlQuery(mutation, {
            returnInput: { borrowingId }
        });
        
        console.log('Return result:', result);
        
        if (!result || !result.createReturn) {
            throw new Error('Gagal mengembalikan buku. Response tidak valid.');
        }
        
        const returnData = result.createReturn;
        // Handle both camelCase and snake_case
        const isLate = returnData.isLate !== undefined ? returnData.isLate : (returnData.is_late !== undefined ? returnData.is_late : false);
        const daysLate = returnData.daysLate || returnData.days_late || 0;
        const returnId = returnData.returnId || returnData.return_id || 'N/A';
        
        const message = isLate 
            ? `Buku berhasil dikembalikan! ID: ${returnId}. Terlambat ${daysLate} hari.`
            : `Buku berhasil dikembalikan tepat waktu! ID: ${returnId}`;
        
        showMessage('dashboard-message', message, isLate ? 'error' : 'success');
        
        closeReturnModal();
        await loadBooks(); // Reload to update status
    } catch (error) {
        showMessage('dashboard-message', `Error: ${error.message}`, 'error');
    }
}

// ========== TAB NAVIGATION ==========

function showTab(tabName, evt) {
    // content
    document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
    const targetTab = document.getElementById(`${tabName}-tab`);
    if (targetTab) targetTab.classList.add('active');

    // top tabs
    document.querySelectorAll('.tab-button').forEach(btn => btn.classList.remove('active'));
    const topBtn = document.querySelector(`.tab-button[data-tab="${tabName}"]`);
    if (topBtn) topBtn.classList.add('active');

    // sidebar
    document.querySelectorAll('.menu-item').forEach(mi => mi.classList.remove('active'));
    const sideItem = document.querySelector(`.menu-item[data-tab="${tabName}"]`);
    if (sideItem) sideItem.classList.add('active');

    // tab-specific behavior
    if (tabName === 'dashboard') {
        loadBooks();
    } else if (tabName === 'members') {
        loadMembers();
    } else if (tabName === 'borrowing') {
        loadBooksForBorrowing();
        loadBorrowings();

        // Default due date: +7 days for borrowing tab form
        const dueInput = document.getElementById('borrow-due-date');
        if (dueInput) {
            const today = new Date();
            const due = new Date(today.getFullYear(), today.getMonth(), today.getDate() + 7);
            const yyyy = due.getFullYear();
            const mm = String(due.getMonth() + 1).padStart(2, '0');
            const dd = String(due.getDate()).padStart(2, '0');
            dueInput.value = `${yyyy}-${mm}-${dd}`;
        }

        // Prefill borrower if logged in
        const memberIdInput = document.getElementById('borrow-member-id');
        const memberNameInput = document.getElementById('borrow-member-name');
        if (currentUser && (currentUser.memberId || currentUser.member_id)) {
            if (memberIdInput && !memberIdInput.value) memberIdInput.value = currentUser.memberId || currentUser.member_id;
            if (memberNameInput && !memberNameInput.value) memberNameInput.value = currentUser.name || '';
        }
    } else if (tabName === 'return') {
        loadReturns();
    }
}

// ========== MEMBERS ==========

async function loadMembers() {
    const membersList = document.getElementById('members-list');
    if (!membersList) return;
    
    // show skeleton while loading
    showMembersSkeleton(5);

    try {
        const query = `
            query {
                members {
                    id
                    memberId
                    name
                    email
                    phone
                    address
                    status
                    role
                }
            }
        `;

        const data = await graphqlQuery(query);
        const members = data.members || [];

        if (members.length === 0) {
            membersList.innerHTML = '<p style="text-align: center; padding: 20px; color: #666;">Belum ada anggota terdaftar.</p>';
            return;
        }

        membersList.innerHTML = `
            <table class="table">
                <thead>
                    <tr>
                        <th>ID Anggota</th>
                        <th>Nama</th>
                        <th>Email</th>
                        <th>Telepon</th>
                        <th>Role</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
                    ${members.map(member => {
                        // Handle both camelCase and snake_case
                        const memberId = member.memberId || member.member_id || '';
                        const name = member.name || '';
                        const email = member.email || '';
                        const phone = member.phone || '-';
                        const status = member.status || 'active';
                        const role = (member.role || 'member').toLowerCase();

                        // show role selector only to admins
                        const roleCell = (currentUser && (currentUser.role === 'admin'))
                            ? `<select onchange="setMemberRole(${member.id}, this.value)">
                                    <option value="member" ${role === 'member' ? 'selected' : ''}>Member</option>
                                    <option value="admin" ${role === 'admin' ? 'selected' : ''}>Admin</option>
                                </select>`
                            : `${role.charAt(0).toUpperCase() + role.slice(1)}`;

                        return `
                        <tr>
                            <td>${memberId}</td>
                            <td>${name}</td>
                            <td>${email}</td>
                            <td>${phone}</td>
                            <td>${roleCell}</td>
                            <td><span class="book-status ${status === 'active' ? 'available' : 'unavailable'}">${status}</span></td>
                        </tr>
                    `;
                    }).join('')}
                </tbody>
            </table>
        `;
    } catch (error) {
        membersList.innerHTML = `<p style="color: red; padding: 20px;">Error: ${error.message}</p>`;
    }
}

function showMembersSkeleton(count = 4) {
    const el = document.getElementById('members-list');
    if (!el) return;
    const rows = Array.from({length: count}).map(() => `
        <tr>
            <td><div class="skeleton skeleton-line short" style="height:14px;width:80px;border-radius:6px;"></div></td>
            <td><div class="skeleton skeleton-line long" style="height:14px;width:180px;border-radius:6px;"></div></td>
            <td><div class="skeleton skeleton-line medium" style="height:14px;width:160px;border-radius:6px;"></div></td>
            <td><div class="skeleton skeleton-line short" style="height:14px;width:90px;border-radius:6px;"></div></td>
            <td><div class="skeleton skeleton-line short" style="height:14px;width:70px;border-radius:6px;"></div></td>
        </tr>
    `).join('');

    el.innerHTML = `
        <table class="table">
            <thead>
                <tr>
                    <th>ID Anggota</th>
                    <th>Nama</th>
                    <th>Email</th>
                    <th>Telepon</th>
                    <th>Role</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
                ${rows}
            </tbody>
        </table>
    `;
}

document.getElementById('add-member-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();

    const memberInput = {
        memberId: document.getElementById('member-id').value.trim(),
        name: document.getElementById('member-name').value.trim(),
        email: document.getElementById('member-email').value.trim(),
        phone: document.getElementById('member-phone').value.trim() || null,
        address: document.getElementById('member-address').value.trim() || null
    };

    try {
        const mutation = `
            mutation CreateMember($memberInput: MemberInput!) {
                createMember(memberInput: $memberInput) {
                    id
                    memberId
                    name
                    role
                }
            }
        `;

        const result = await graphqlQuery(mutation, { memberInput });
        console.log('Member created:', result);
        showMessage('members-message', 'Anggota berhasil didaftarkan!', 'success');
        document.getElementById('add-member-form').reset();
        await loadMembers();
    } catch (error) {
        showMessage('members-message', `Error: ${error.message}`, 'error');
    }
});

// ========== BORROWING ==========

async function loadBooksForBorrowing() {
    const select = document.getElementById('borrow-book-id');
    if (!select) return;
    
    try {
        const query = `
            query {
                books {
                    id
                    title
                    author
                    availableCopies
                }
            }
        `;

        const data = await graphqlQuery(query);
        const books = data.books || [];

        select.innerHTML = '<option value="">-- Pilih Buku --</option>';
        books.filter(book => book.availableCopies > 0).forEach(book => {
            const option = document.createElement('option');
            option.value = book.id;
            option.textContent = `${book.title} - ${book.author} (Tersedia: ${book.availableCopies})`;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Error loading books:', error);
    }
}

async function loadBorrowings() {
    const borrowingsList = document.getElementById('borrowings-list');
    if (!borrowingsList) return;

    // show skeleton while loading
    showBorrowingsSkeleton(5);

    try {
        const query = `
            query {
                borrowings {
                    id
                    borrowingId
                    bookId
                    memberId
                    borrowDate
                    dueDate
                    status
                }
            }
        `;

        const data = await graphqlQuery(query);
        const borrowings = data.borrowings || [];

        if (borrowings.length === 0) {
            borrowingsList.innerHTML = '<p style="text-align: center; padding: 20px; color: #666;">Belum ada peminjaman.</p>';
            return;
        }

        borrowingsList.innerHTML = `
            <table class="table">
                <thead>
                    <tr>
                        <th>ID Peminjaman</th>
                        <th>ID Buku</th>
                        <th>ID Anggota</th>
                        <th>Tanggal Pinjam</th>
                        <th>Jatuh Tempo</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
                    ${borrowings.map(borrowing => `
                        <tr>
                            <td>${borrowing.borrowingId}</td>
                            <td>${borrowing.bookId}</td>
                            <td>${borrowing.memberId}</td>
                            <td>${new Date(borrowing.borrowDate).toLocaleDateString('id-ID')}</td>
                            <td>${new Date(borrowing.dueDate).toLocaleDateString('id-ID')}</td>
                            <td><span class="book-status ${borrowing.status === 'borrowed' ? 'available' : 'unavailable'}">${borrowing.status}</span></td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    } catch (error) {
        borrowingsList.innerHTML = `<p style="color: red; padding: 20px;">Error: ${error.message}</p>`;
    }
}

function showBorrowingsSkeleton(count = 4) {
    const el = document.getElementById('borrowings-list');
    if (!el) return;
    const rows = Array.from({length: count}).map(() => `
        <tr>
            <td><div class="skeleton skeleton-line short" style="height:14px;width:120px;border-radius:6px;"></div></td>
            <td><div class="skeleton skeleton-line short" style="height:14px;width:80px;border-radius:6px;"></div></td>
            <td><div class="skeleton skeleton-line short" style="height:14px;width:90px;border-radius:6px;"></div></td>
            <td><div class="skeleton skeleton-line medium" style="height:14px;width:140px;border-radius:6px;"></div></td>
            <td><div class="skeleton skeleton-line medium" style="height:14px;width:140px;border-radius:6px;"></div></td>
            <td><div class="skeleton skeleton-line short" style="height:14px;width:80px;border-radius:6px;"></div></td>
        </tr>
    `).join('');

    el.innerHTML = `
        <table class="table">
            <thead>
                <tr>
                    <th>ID Peminjaman</th>
                    <th>ID Buku</th>
                    <th>ID Anggota</th>
                    <th>Tanggal Pinjam</th>
                    <th>Jatuh Tempo</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
                ${rows}
            </tbody>
        </table>
    `;
}

document.getElementById('borrow-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();

    const dueDateStr = document.getElementById('borrow-due-date')?.value?.trim();
    if (!dueDateStr) {
        showMessage('borrowing-message', 'Jatuh tempo wajib diisi', 'error');
        return;
    }

    const dueIso = new Date(`${dueDateStr}T23:59:59`).toISOString();

    const borrowingInput = {
        bookId: parseInt(document.getElementById('borrow-book-id').value),
        memberId: document.getElementById('borrow-member-id').value.trim(),
        dueDate: dueIso,
    };

    try {
        const mutation = `
            mutation CreateBorrowing($borrowingInput: BorrowingInput!) {
                createBorrowing(borrowingInput: $borrowingInput) {
                    id
                    borrowingId
                    bookId
                    memberId
                    dueDate
                }
            }
        `;

        const result = await graphqlQuery(mutation, { borrowingInput });
        
        if (!result || !result.createBorrowing) {
            throw new Error('Gagal meminjam buku. Response tidak valid.');
        }
        
        const borrowing = result.createBorrowing;
        const borrowingId = borrowing.borrowingId || borrowing.borrowing_id || 'N/A';
        
        showMessage('borrowing-message', 
            `Buku berhasil dipinjam! ID: ${borrowingId}`, 
            'success');
        document.getElementById('borrow-form').reset();
        loadBooksForBorrowing();
        loadBorrowings();
    } catch (error) {
        showMessage('borrowing-message', `Error: ${error.message}`, 'error');
    }
});

// ========== RETURN ==========

async function loadReturns() {
    const returnsList = document.getElementById('returns-list');
    if (!returnsList) return;

    // show skeleton while loading
    showReturnsSkeleton(5);

    try {
        const query = `
            query {
                returns {
                    id
                    returnId
                    borrowingId
                    bookId
                    memberId
                    returnDate
                    isLate
                    daysLate
                    status
                }
            }
        `;

        const data = await graphqlQuery(query);
        const returns = data.returns || [];

        if (returns.length === 0) {
            returnsList.innerHTML = '<p style="text-align: center; padding: 20px; color: #666;">Belum ada pengembalian.</p>';
            return;
        }

        returnsList.innerHTML = `
            <table class="table">
                <thead>
                    <tr>
                        <th>ID Pengembalian</th>
                        <th>ID Peminjaman</th>
                        <th>ID Buku</th>
                        <th>ID Anggota</th>
                        <th>Tanggal Kembali</th>
                        <th>Status</th>
                        <th>Keterlambatan</th>
                    </tr>
                </thead>
                <tbody>
                    ${returns.map(ret => `
                        <tr>
                            <td>${ret.returnId || ret.return_id || ''}</td>
                            <td>${ret.borrowingId || ret.borrowing_id || ''}</td>
                            <td>${ret.bookId || ret.book_id || ''}</td>
                            <td>${ret.memberId || ret.member_id || ''}</td>
                            <td>${ret.returnDate || ret.return_date ? new Date(ret.returnDate || ret.return_date).toLocaleDateString('id-ID') : '-'}</td>
                            <td><span class="book-status ${(ret.isLate !== undefined ? ret.isLate : (ret.is_late !== undefined ? ret.is_late : false)) ? 'unavailable' : 'available'}">${ret.status || ''}</span></td>
                            <td>${(ret.isLate !== undefined ? ret.isLate : (ret.is_late !== undefined ? ret.is_late : false)) ? `${ret.daysLate || ret.days_late || 0} hari terlambat` : 'Tepat waktu'}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    } catch (error) {
        returnsList.innerHTML = `<p style="color: red; padding: 20px;">Error: ${error.message}</p>`;
    }
}

function showReturnsSkeleton(count = 4) {
    const el = document.getElementById('returns-list');
    if (!el) return;
    const rows = Array.from({length: count}).map(() => `
        <tr>
            <td><div class="skeleton skeleton-line short" style="height:14px;width:120px;border-radius:6px;"></div></td>
            <td><div class="skeleton skeleton-line short" style="height:14px;width:100px;border-radius:6px;"></div></td>
            <td><div class="skeleton skeleton-line short" style="height:14px;width:90px;border-radius:6px;"></div></td>
            <td><div class="skeleton skeleton-line short" style="height:14px;width:90px;border-radius:6px;"></div></td>
            <td><div class="skeleton skeleton-line medium" style="height:14px;width:140px;border-radius:6px;"></div></td>
            <td><div class="skeleton skeleton-line short" style="height:14px;width:80px;border-radius:6px;"></div></td>
            <td><div class="skeleton skeleton-line short" style="height:14px;width:120px;border-radius:6px;"></div></td>
        </tr>
    `).join('');

    el.innerHTML = `
        <table class="table">
            <thead>
                <tr>
                    <th>ID Pengembalian</th>
                    <th>ID Peminjaman</th>
                    <th>ID Buku</th>
                    <th>ID Anggota</th>
                    <th>Tanggal Kembali</th>
                    <th>Status</th>
                    <th>Keterlambatan</th>
                </tr>
            </thead>
            <tbody>
                ${rows}
            </tbody>
        </table>
    `;
}

document.getElementById('return-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();

    const returnInput = {
        borrowingId: document.getElementById('return-borrowing-id').value.trim()
    };

    try {
        const mutation = `
            mutation CreateReturn($returnInput: ReturnInput!) {
                createReturn(returnInput: $returnInput) {
                    id
                    returnId
                    isLate
                    daysLate
                }
            }
        `;

        const result = await graphqlQuery(mutation, { returnInput });
        
        console.log('Return result:', result);
        
        if (!result || !result.createReturn) {
            throw new Error('Gagal mengembalikan buku. Response tidak valid.');
        }
        
        const returnData = result.createReturn;
        // Handle both camelCase and snake_case
        const isLate = returnData.isLate !== undefined ? returnData.isLate : (returnData.is_late !== undefined ? returnData.is_late : false);
        const daysLate = returnData.daysLate || returnData.days_late || 0;
        const returnId = returnData.returnId || returnData.return_id || 'N/A';
        
        const message = isLate 
            ? `Buku berhasil dikembalikan! ID: ${returnId}. Terlambat ${daysLate} hari.`
            : `Buku berhasil dikembalikan tepat waktu! ID: ${returnId}`;
        
        showMessage('return-message', message, isLate ? 'error' : 'success');
        document.getElementById('return-form').reset();
        loadReturns();
        loadBorrowings();
    } catch (error) {
        showMessage('return-message', `Error: ${error.message}`, 'error');
    }
});

// ========== BOOKS MANAGEMENT ==========

document.getElementById('add-book-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();

    const bookInput = {
        isbn: document.getElementById('book-isbn').value.trim(),
        title: document.getElementById('book-title').value.trim(),
        author: document.getElementById('book-author').value.trim(),
        publisher: document.getElementById('book-publisher').value.trim() || null,
        year: document.getElementById('book-year').value ? parseInt(document.getElementById('book-year').value) : null,
        totalCopies: parseInt(document.getElementById('book-copies').value),
        description: document.getElementById('book-description').value.trim() || null
    };

    try {
        const mutation = `
            mutation CreateBook($bookInput: BookInput!) {
                createBook(bookInput: $bookInput) {
                    id
                    title
                    isbn
                }
            }
        `;

        const result = await graphqlQuery(mutation, { bookInput });
        console.log('Book created result:', result);
        
        // Check if book was actually created
        if (!result || !result.createBook) {
            throw new Error('Gagal membuat buku. Response tidak valid.');
        }
        
        showMessage('books-message', 'Buku berhasil ditambahkan!', 'success');
        document.getElementById('add-book-form').reset();
        
        // Reload books - wait a bit to ensure data is committed
        await new Promise(resolve => setTimeout(resolve, 500));
        await loadBooks();
        
        // Switch to dashboard tab
        const dashboardBtn = Array.from(document.querySelectorAll('.tab-button')).find(btn => 
            btn.textContent.includes('Dashboard') || btn.textContent.includes('🏠')
        );
        if (dashboardBtn) {
            dashboardBtn.click();
        }
    } catch (error) {
        console.error('Error creating book:', error);
        const errorMessage = error.message || 'Gagal menambahkan buku. Silakan coba lagi.';
        showMessage('books-message', `Error: ${errorMessage}`, 'error');
    }
});

// Close modals when clicking outside
window.onclick = function(event) {
    const authModal = document.getElementById('auth-modal');
    const borrowModal = document.getElementById('borrow-modal');
    const returnModal = document.getElementById('return-modal');
    const detailModal = document.getElementById('detail-modal');
    
    if (event.target === authModal) {
        closeAuthModal();
    }
    if (event.target === borrowModal) {
        closeBorrowModal();
    }
    if (event.target === returnModal) {
        closeReturnModal();
    }
    if (event.target === detailModal) {
        closeDetailModal();
    }
}

// ===== Additional UI helpers: Book Detail & Sharing =====n
function openBookDetail(bookId) {
    const book = allBooks.find(b => b.id === bookId);
    if (!book) return;

    const html = `
        <div style="display:flex; gap:18px;">
            <div style="width:220px; flex-shrink:0;">
                ${book.coverImage ? `<img src="${book.coverImage}" style="width:100%;border-radius:8px;object-fit:cover;"/>` : `<div style="width:100%;height:280px;background:linear-gradient(135deg,var(--primary),var(--primary-hover));border-radius:8px;display:flex;align-items:center;justify-content:center;color:#fff;font-size:34px;">📖</div>`}
            </div>
            <div style="flex:1">
                <h2 style="margin-top:0">${book.title}</h2>
                <p><strong>Author:</strong> ${book.author}</p>
                <p><strong>Publisher:</strong> ${book.publisher || '—'}</p>
                <p><strong>Year:</strong> ${book.year || '—'}</p>
                <p style="margin-top:12px;">${book.description || 'Tidak ada deskripsi.'}</p>
            </div>
        </div>
    `;

    const modal = document.getElementById('detail-modal');
    document.getElementById('detail-modal-content').innerHTML = html;
    modal.classList.add('show');
    modal.style.display = 'block';
}

function closeDetailModal() {
    const el = document.getElementById('detail-modal');
    if (el) {
        el.classList.remove('show');
        setTimeout(() => { el.style.display = 'none'; }, 220);
    }
    const content = document.getElementById('detail-modal-content');
    if (content) content.innerHTML = '';
}

function shareBook(bookId) {
    const url = `${location.origin}${location.pathname}#book-${bookId}`;
    if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(() => {
            showMessage('dashboard-message', 'Link buku disalin ke clipboard!', 'success');
        }).catch(() => {
            showMessage('dashboard-message', 'Gagal menyalin link', 'error');
        });
    } else {
        const el = document.createElement('textarea');
        el.value = url;
        document.body.appendChild(el);
        el.select();
        try {
            document.execCommand('copy');
            showMessage('dashboard-message', 'Link buku disalin ke clipboard!', 'success');
        } catch (e) {
            showMessage('dashboard-message', 'Gagal menyalin link', 'error');
        }
        document.body.removeChild(el);
    }
}

function handleCategoryChange() {
    const cat = document.getElementById('category-select')?.value;
    showMessage('dashboard-message', `Filter kategori: ${cat}`, 'success');
}
