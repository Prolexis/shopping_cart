import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { PedidosListaComponent } from './lista/pedidos-lista.component';

const routes: Routes = [{ path: '', component: PedidosListaComponent }];

@NgModule({
  declarations: [PedidosListaComponent],
  imports: [CommonModule, RouterModule.forChild(routes)],
})
export class PedidosModule {}
