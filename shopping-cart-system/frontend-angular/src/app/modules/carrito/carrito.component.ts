import { Component, OnInit } from '@angular/core';
import { Router } from '@angular/router';
import { CartService } from '../../services/cart.service';

@Component({
  selector: 'app-carrito',
  templateUrl: './carrito.component.html',
})
export class CarritoComponent implements OnInit {
  carrito: any = null;
  loading = true;
  procesando = false;
  mensaje = '';
  mensajeTipo = '';

  constructor(private cartService: CartService, private router: Router) {}

  ngOnInit(): void {
    this.cargarCarrito();
  }

  cargarCarrito(): void {
    this.loading = true;
    this.cartService.getCart().subscribe({
      next: (data) => {
        this.carrito = data;
        this.loading = false;
      },
      error: () => {
        this.mostrarMensaje('Error al cargar el carrito', 'danger');
        this.loading = false;
      },
    });
  }

  actualizarCantidad(itemId: number, cantidad: number): void {
    if (cantidad < 1) return;
    this.cartService.updateItem(itemId, cantidad).subscribe({
      next: () => this.cargarCarrito(),
      error: (err) => this.mostrarMensaje(err.error?.detail || 'Error al actualizar', 'danger'),
    });
  }

  eliminarItem(itemId: number): void {
    this.cartService.removeItem(itemId).subscribe({
      next: () => {
        this.mostrarMensaje('Producto eliminado del carrito', 'warning');
        this.cargarCarrito();
      },
      error: () => this.mostrarMensaje('Error al eliminar el item', 'danger'),
    });
  }

  checkout(): void {
    if (!confirm('¿Confirmar la compra?')) return;
    this.procesando = true;
    this.cartService.checkout().subscribe({
      next: (pedido) => {
        this.mostrarMensaje(`✅ ¡Compra realizada! Pedido #${pedido.id}`, 'success');
        this.procesando = false;
        setTimeout(() => this.router.navigate(['/pedidos']), 2000);
      },
      error: (err) => {
        this.mostrarMensaje(err.error?.detail || 'Error al procesar la compra', 'danger');
        this.procesando = false;
      },
    });
  }

  mostrarMensaje(texto: string, tipo: string): void {
    this.mensaje = texto;
    this.mensajeTipo = tipo;
    setTimeout(() => (this.mensaje = ''), 4000);
  }
}
