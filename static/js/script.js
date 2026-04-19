/* =====================================================================
   Shiv Shakti Computers — Main JavaScript
   ===================================================================== */

// ── Delete confirmation popup ──────────────────────────────────────────────
document.querySelectorAll('[data-delete-form]').forEach((form) => {
  form.addEventListener('submit', (e) => {
    if (!window.confirm('Are you sure you want to delete this product?\nThis action cannot be undone.')) {
      e.preventDefault();
    }
  });
});

// ── Image preview on file select ───────────────────────────────────────────
const fileInput   = document.querySelector('[data-file-input]');
const previewImg  = document.querySelector('[data-preview-img]');
const previewWrap = document.querySelector('[data-preview-wrap]');
const placeholder = document.querySelector('[data-placeholder]');

if (fileInput && previewWrap) {
  // Click on the wrapper triggers file picker
  previewWrap.addEventListener('click', () => fileInput.click());

  fileInput.addEventListener('change', () => {
    const file = fileInput.files && fileInput.files[0];
    if (!file) return;

    // Validate type client-side
    const allowed = ['image/jpeg', 'image/jpg', 'image/png'];
    if (!allowed.includes(file.type)) {
      alert('Only JPG and PNG images are allowed.');
      fileInput.value = '';
      return;
    }

    // Validate size (2 MB)
    if (file.size > 2 * 1024 * 1024) {
      alert('Image must be smaller than 2 MB.');
      fileInput.value = '';
      return;
    }

    const reader = new FileReader();
    reader.onload = (ev) => {
      if (previewImg) {
        previewImg.src   = String(ev.target.result);
        previewImg.style.display = 'block';
      }
      if (placeholder) placeholder.style.display = 'none';
      previewWrap.classList.add('has-image');
    };
    reader.readAsDataURL(file);
  });
}

// ── Auto-dismiss flash messages after 5 s ─────────────────────────────────
document.querySelectorAll('.flash').forEach((msg) => {
  setTimeout(() => {
    msg.style.transition = 'opacity .5s, transform .5s';
    msg.style.opacity    = '0';
    msg.style.transform  = 'translateY(-8px)';
    setTimeout(() => msg.remove(), 500);
  }, 5000);
});

// ── Price field: allow only digits & one decimal ──────────────────────────
const priceInput = document.querySelector('[data-price-input]');
if (priceInput) {
  priceInput.addEventListener('input', () => {
    priceInput.value = priceInput.value.replace(/[^0-9.]/g, '');
    const parts = priceInput.value.split('.');
    if (parts.length > 2) priceInput.value = parts[0] + '.' + parts.slice(1).join('');
  });
}

// ── Client-side form validation ────────────────────────────────────────────
const productForm = document.querySelector('[data-product-form]');
if (productForm) {
  productForm.addEventListener('submit', (e) => {
    let valid = true;

    const nameField  = productForm.querySelector('[name="name"]');
    const priceField = productForm.querySelector('[name="price"]');

    if (!nameField.value.trim()) {
      showFieldError(nameField, 'Product name is required.');
      valid = false;
    } else {
      clearFieldError(nameField);
    }

    if (!priceField.value.trim()) {
      showFieldError(priceField, 'Price is required.');
      valid = false;
    } else if (isNaN(Number(priceField.value)) || Number(priceField.value) < 0) {
      showFieldError(priceField, 'Enter a valid positive price.');
      valid = false;
    } else {
      clearFieldError(priceField);
    }

    if (!valid) e.preventDefault();
  });
}

function showFieldError(field, msg) {
  field.classList.add('error');
  let hint = field.nextElementSibling;
  if (!hint || !hint.classList.contains('field-error')) {
    hint = document.createElement('p');
    hint.className = 'form-hint field-error';
    hint.style.color = 'var(--red)';
    field.insertAdjacentElement('afterend', hint);
  }
  hint.textContent = msg;
}

function clearFieldError(field) {
  field.classList.remove('error');
  const hint = field.nextElementSibling;
  if (hint && hint.classList.contains('field-error')) hint.remove();
}
