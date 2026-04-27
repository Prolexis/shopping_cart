import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormsModule } from '@angular/forms';
import { RouterModule, Routes } from '@angular/router';
import { ProductosListaComponent } from './lista/productos-lista.component';
import { ProductoFormComponent } from './form/producto-form.component';
import { AdminGuard } from '../../guards/auth.guard';

const routes: Routes = [
  { path: '', component: ProductosListaComponent },
  { path: 'nuevo', component: ProductoFormComponent, canActivate: [AdminGuard] },
  { path: 'editar/:id', component: ProductoFormComponent, canActivate: [AdminGuard] },
];

@NgModule({
  declarations: [ProductosListaComponent, ProductoFormComponent],
  imports: [CommonModule, ReactiveFormsModule, FormsModule, RouterModule.forChild(routes)],
})
export class ProductosModule {}
