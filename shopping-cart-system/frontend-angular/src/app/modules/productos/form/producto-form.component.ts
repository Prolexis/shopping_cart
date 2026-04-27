import { Component, OnInit } from '@angular/core';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import { ProductoService } from '../../../services/producto.service';

@Component({
  selector: 'app-producto-form',
  templateUrl: './producto-form.component.html',
})
export class ProductoFormComponent implements OnInit {
  form: FormGroup;
  isEditing = false;
  productoId: number | null = null;
  loading = false;
  error = '';

  constructor(
    private fb: FormBuilder,
    private productoService: ProductoService,
    private router: Router,
    private route: ActivatedRoute
  ) {
    this.form = this.fb.group({
      nombre: ['', Validators.required],
      descripcion: [''],
      precio: [0, [Validators.required, Validators.min(0.01)]],
      stock: [0, [Validators.required, Validators.min(0)]],
      categoria: [''],
      imagen_url: [''],
      activo: [true],
    });
  }

  ngOnInit(): void {
    const id = this.route.snapshot.params['id'];
    if (id) {
      this.isEditing = true;
      this.productoId = +id;
      this.productoService.getProducto(this.productoId).subscribe({
        next: (p) => this.form.patchValue(p),
        error: () => this.router.navigate(['/productos']),
      });
    }
  }

  onSubmit(): void {
    if (this.form.invalid) return;
    this.loading = true;
    this.error = '';

    const op = this.isEditing
      ? this.productoService.updateProducto(this.productoId!, this.form.value)
      : this.productoService.createProducto(this.form.value);

    op.subscribe({
      next: () => this.router.navigate(['/productos']),
      error: (err) => {
        this.error = err.error?.detail || 'Error al guardar';
        this.loading = false;
      },
    });
  }
}
