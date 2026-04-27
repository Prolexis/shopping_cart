import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

@Injectable({ providedIn: 'root' })
export class CartService {
  private apiUrl = `${environment.apiUrl}/carrito`;

  constructor(private http: HttpClient) {}

  getCart(): Observable<any> { return this.http.get(this.apiUrl); }

  addItem(productoId: number, cantidad: number): Observable<any> {
    return this.http.post(`${this.apiUrl}/items`, { producto_id: productoId, cantidad });
  }

  updateItem(itemId: number, cantidad: number): Observable<any> {
    return this.http.put(`${this.apiUrl}/items/${itemId}`, { cantidad });
  }

  removeItem(itemId: number): Observable<any> {
    return this.http.delete(`${this.apiUrl}/items/${itemId}`);
  }

  checkout(): Observable<any> {
    return this.http.post(`${this.apiUrl}/checkout`, {});
  }
}
