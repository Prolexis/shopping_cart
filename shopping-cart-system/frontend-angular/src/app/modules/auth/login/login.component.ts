import { Component } from '@angular/core';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { Router } from '@angular/router';
import { AuthService } from '../../../services/auth.service';

@Component({
  selector: 'app-login',
  templateUrl: './login.component.html',
  styles: [`
    .auth-container { min-height:100vh; display:flex; align-items:center; justify-content:center; background:linear-gradient(135deg,#1F4E79 0%,#2E75B6 100%); padding:2rem; }
    .auth-card { background:white; border-radius:20px; padding:2.5rem 2rem; width:100%; max-width:420px; box-shadow:0 20px 60px rgba(0,0,0,0.2); }
    .logo-ring { width:60px; height:60px; border-radius:50%; background:#E6F1FB; display:flex; align-items:center; justify-content:center; margin:0 auto 1rem; }
    .card-title { text-align:center; font-size:1.4rem; font-weight:700; color:#1F4E79; margin-bottom:4px; }
    .card-sub { text-align:center; font-size:0.85rem; color:#888; margin-bottom:1.25rem; }
    .roles-row { display:flex; gap:8px; justify-content:center; margin-bottom:1.5rem; }
    .role-badge { padding:4px 14px; border-radius:999px; font-size:11px; font-weight:600; }
    .badge-admin { background:#E6F1FB; color:#0C447C; }
    .badge-client { background:#EAF3DE; color:#27500A; }
    .field { margin-bottom:1.25rem; }
    .field label { display:block; font-size:13px; font-weight:600; color:#444; margin-bottom:6px; }
    .input-wrap { position:relative; display:flex; align-items:center; }
    .input-wrap .form-control { width:100%; padding:11px 42px 11px 14px; border:1.5px solid #E0E0E0; border-radius:10px; font-size:14px; color:#333; background:#FAFAFA; transition:border-color 0.2s; }
    .input-wrap .form-control:focus { border-color:#2E75B6; box-shadow:0 0 0 3px rgba(46,117,182,0.15); background:white; outline:none; }
    .input-wrap .form-control.is-invalid { border-color:#E24B4A; }
    .input-icon { position:absolute; right:14px; color:#AAA; display:flex; align-items:center; pointer-events:none; }
    .eye-btn { pointer-events:all; cursor:pointer; }
    .eye-btn:hover { color:#2E75B6; }
    .invalid-feedback { display:block; font-size:12px; color:#A32D2D; margin-top:5px; }
    .btn-submit { width:100%; padding:12px; background:#1F4E79; color:white; border:none; border-radius:10px; font-size:15px; font-weight:600; cursor:pointer; transition:background 0.2s,transform 0.1s; margin-top:0.5rem; }
    .btn-submit:hover { background:#0C447C; }
    .btn-submit:active { transform:scale(0.98); }
    .btn-submit:disabled { background:#B5D4F4; cursor:not-allowed; }
    .divider { display:flex; align-items:center; gap:12px; margin:1.5rem 0; }
    .divider hr { flex:1; border:none; border-top:1px solid #EEE; }
    .divider span { font-size:12px; color:#CCC; }
    .register-row { text-align:center; font-size:13px; color:#888; margin:0; }
    .register-row a { color:#1F4E79; font-weight:600; text-decoration:none; }
  `]
})

export class LoginComponent {
  form: FormGroup;
  error = '';
  loading = false;
  showPass = false;

  constructor(
    private fb: FormBuilder,
    private authService: AuthService,
    private router: Router
  ) {
    this.form = this.fb.group({
      email: ['', [Validators.required, Validators.email]],
      password: ['', [Validators.required, Validators.minLength(6)]],
    });
  }

  onSubmit() {
    if (this.form.invalid) return;
    this.loading = true;
    this.error = '';
    const { email, password } = this.form.value;
    this.authService.login(email, password).subscribe({
      next: () => this.router.navigate(['/productos']),
      error: () => {
        this.error = 'Email o contraseña incorrectos';
        this.loading = false;
      },
    });
  }
}
