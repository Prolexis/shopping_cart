import { Component, OnInit } from '@angular/core';
import { ProductoService } from '../../../services/producto.service';
import { CartService } from '../../../services/cart.service';
import { AuthService } from '../../../services/auth.service';

@Component({
  selector: 'app-productos-lista',
  templateUrl: './productos-lista.component.html',
})
export class ProductosListaComponent implements OnInit {
  productos: any[] = [];
  productosFiltrados: any[] = [];
  categorias: string[] = [];
  categoriaSeleccionada = '';
  busqueda = '';
  loading = true;
  mensaje = '';
  mensajeTipo = '';

  constructor(
    private productoService: ProductoService,
    private cartService: CartService,
    public authService: AuthService
  ) {}

  ngOnInit(): void {
    this.cargarProductos();
  }

  cargarProductos(): void {
    this.loading = true;
    this.productoService.getProductos().subscribe({
      next: (data) => {
        this.productos = data;
        this.productosFiltrados = data;
        this.categorias = [...new Set(data.map((p: any) => p.categoria).filter(Boolean))];
        this.loading = false;
      },
      error: () => {
        this.mostrarMensaje('Error al cargar productos', 'danger');
        this.loading = false;
      },
    });
  }

  filtrar(): void {
    this.productosFiltrados = this.productos.filter((p) => {
      const coincideBusqueda =
        !this.busqueda ||
        p.nombre.toLowerCase().includes(this.busqueda.toLowerCase()) ||
        (p.descripcion && p.descripcion.toLowerCase().includes(this.busqueda.toLowerCase()));
      const coincideCategoria =
        !this.categoriaSeleccionada || p.categoria === this.categoriaSeleccionada;
      return coincideBusqueda && coincideCategoria;
    });
  }

  agregarAlCarrito(productoId: number): void {
    this.cartService.addItem(productoId, 1).subscribe({
      next: () => this.mostrarMensaje('✅ Producto agregado al carrito', 'success'),
      error: (err) =>
        this.mostrarMensaje(err.error?.detail || 'Error al agregar', 'danger'),
    });
  }

  eliminarProducto(id: number): void {
    if (!confirm('¿Eliminar este producto?')) return;
    this.productoService.deleteProducto(id).subscribe({
      next: () => {
        this.mostrarMensaje('Producto eliminado', 'success');
        this.cargarProductos();
      },
      error: () => this.mostrarMensaje('Error al eliminar', 'danger'),
    });
  }

  mostrarMensaje(texto: string, tipo: string): void {
    this.mensaje = texto;
    this.mensajeTipo = tipo;
    setTimeout(() => (this.mensaje = ''), 3000);
  }

  onImageError(event: Event): void {
    const img = event.target as HTMLImageElement;
    img.src = 'https://placehold.co/400x300/CCCCCC/666666?text=Sin+imagen';
  }
}

