import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { CarritoComponent } from './carrito.component';

const routes: Routes = [{ path: '', component: CarritoComponent }];

@NgModule({
  declarations: [CarritoComponent],
  imports: [CommonModule, RouterModule.forChild(routes)],
})
export class CarritoModule {}
