import { Component, OnInit } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../../../environments/environment';

@Component({
  selector: 'app-pedidos-lista',
  templateUrl: './pedidos-lista.component.html',
})
export class PedidosListaComponent implements OnInit {
  pedidos: any[] = [];
  loading = true;
  pedidoExpandido: number | null = null;
  error = '';

  constructor(private http: HttpClient) {}

  ngOnInit(): void {
    this.http.get<any[]>(`${environment.apiUrl}/pedidos/`).subscribe({
      next: (data) => {
        this.pedidos = data;
        this.loading = false;
      },
      error: () => {
        this.error = 'Error al cargar los pedidos';
        this.loading = false;
      },
    });
  }

  toggleDetalle(id: number): void {
    this.pedidoExpandido = this.pedidoExpandido === id ? null : id;
  }
}
