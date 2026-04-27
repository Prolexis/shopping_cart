import { Component } from '@angular/core';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../../environments/environment';

@Component({
  selector: 'app-reportes',
  templateUrl: './reportes.component.html',
})
export class ReportesComponent {
  formOperacional: FormGroup;
  loadingOp = false;
  loadingGestion = false;
  mensajeOp = '';
  mensajeGestion = '';

  constructor(private fb: FormBuilder, private http: HttpClient) {
    this.formOperacional = this.fb.group({
      fecha_inicio: ['', Validators.required],
      fecha_fin: ['', Validators.required],
    });
  }

  descargarOperacional(): void {
    if (this.formOperacional.invalid) return;
    this.loadingOp = true;
    this.mensajeOp = '';

    const { fecha_inicio, fecha_fin } = this.formOperacional.value;
    const url = `${environment.apiUrl}/reportes/operacional?fecha_inicio=${fecha_inicio}&fecha_fin=${fecha_fin}`;

    this.http.get(url, { responseType: 'blob' }).subscribe({
      next: (blob) => {
        const link = document.createElement('a');
        link.href = URL.createObjectURL(blob);
        link.download = `reporte_operacional_${fecha_inicio}_${fecha_fin}.pdf`;
        link.click();
        this.mensajeOp = '✅ Reporte descargado correctamente';
        this.loadingOp = false;
      },
      error: () => {
        this.mensajeOp = '❌ Error al generar el reporte. Verifica que tengas rol admin.';
        this.loadingOp = false;
      },
    });
  }

  descargarGestion(): void {
    this.loadingGestion = true;
    this.mensajeGestion = '';

    this.http.get(`${environment.apiUrl}/reportes/gestion`, { responseType: 'blob' }).subscribe({
      next: (blob) => {
        const link = document.createElement('a');
        link.href = URL.createObjectURL(blob);
        link.download = 'reporte_gestion.pdf';
        link.click();
        this.mensajeGestion = '✅ Reporte descargado correctamente';
        this.loadingGestion = false;
      },
      error: () => {
        this.mensajeGestion = '❌ Error al generar el reporte. Verifica que tengas rol admin.';
        this.loadingGestion = false;
      },
    });
  }
}
