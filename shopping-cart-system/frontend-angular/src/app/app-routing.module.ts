import { NgModule } from '@angular/core';
import { RouterModule, Routes } from '@angular/router';
import { AuthGuard, AdminGuard } from './guards/auth.guard';

const routes: Routes = [
  { path: '', redirectTo: '/productos', pathMatch: 'full' },
  {
    path: 'auth',
    loadChildren: () =>
      import('./modules/auth/auth.module').then((m) => m.AuthModule),
  },
  {
    path: 'productos',
    loadChildren: () =>
      import('./modules/productos/productos.module').then((m) => m.ProductosModule),
    canActivate: [AuthGuard],
  },
  {
    path: 'carrito',
    loadChildren: () =>
      import('./modules/carrito/carrito.module').then((m) => m.CarritoModule),
    canActivate: [AuthGuard],
  },
  {
    path: 'pedidos',
    loadChildren: () =>
      import('./modules/pedidos/pedidos.module').then((m) => m.PedidosModule),
    canActivate: [AuthGuard],
  },
  {
    path: 'reportes',
    loadChildren: () =>
      import('./modules/reportes/reportes.module').then((m) => m.ReportesModule),
    canActivate: [AuthGuard, AdminGuard],
  },
  // Redirigir al login si no está autenticado
  { path: '**', redirectTo: '/auth/login' },
];

@NgModule({
  imports: [RouterModule.forRoot(routes)],
  exports: [RouterModule],
})
export class AppRoutingModule {}
