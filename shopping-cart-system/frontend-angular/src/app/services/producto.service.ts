import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

@Injectable({ providedIn: 'root' })
export class ProductoService {
  private apiUrl = `${environment.apiUrl}/productos`;

  constructor(private http: HttpClient) {}

  getProductos(): Observable<any[]> { return this.http.get<any[]>(this.apiUrl); }
  getProducto(id: number): Observable<any> { return this.http.get<any>(`${this.apiUrl}/${id}`); }
  createProducto(p: any): Observable<any> { return this.http.post(this.apiUrl, p); }
  updateProducto(id: number, p: any): Observable<any> { return this.http.put(`${this.apiUrl}/${id}`, p); }
  deleteProducto(id: number): Observable<any> { return this.http.delete(`${this.apiUrl}/${id}`); }
}
