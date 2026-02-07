import pandas as pd
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.authentication import BasicAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import io
import json
from .models import DatasetHistory
from .serializers import DatasetHistorySerializer, UploadSerializer


@api_view(['POST'])
@authentication_classes([BasicAuthentication])
@permission_classes([IsAuthenticated])
def upload_csv(request):
    try:
        serializer = UploadSerializer(data=request.data)
        if serializer.is_valid():
            csv_file = serializer.validated_data['file']
            
            # Read CSV file
            try:
                df = pd.read_csv(csv_file)
            except Exception as e:
                return Response({'error': f'Error reading CSV file: {str(e)}'}, 
                              status=status.HTTP_400_BAD_REQUEST)
            
            # Validate required columns
            required_columns = ['Equipment Name', 'Type', 'Flowrate', 'Pressure', 'Temperature']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                return Response({'error': f'Missing required columns: {missing_columns}'}, 
                              status=status.HTTP_400_BAD_REQUEST)
            
            # Calculate statistics
            total_count = len(df)
            avg_flowrate = df['Flowrate'].mean()
            avg_pressure = df['Pressure'].mean()
            avg_temperature = df['Temperature'].mean()
            
            # Equipment type distribution
            type_distribution = df['Type'].value_counts().to_dict()
            
            # Keep only last 5 records
            old_records = DatasetHistory.objects.all().order_by('-upload_time')[5:]
            for record in old_records:
                record.delete()
            
            # Save to database
            history = DatasetHistory.objects.create(
                filename=csv_file.name,
                total_count=total_count,
                avg_flowrate=avg_flowrate,
                avg_pressure=avg_pressure,
                avg_temperature=avg_temperature,
                type_distribution=type_distribution
            )
            
            # Return summary
            summary = {
                'id': history.id,
                'total_equipment_count': total_count,
                'average_flowrate': round(avg_flowrate, 2),
                'average_pressure': round(avg_pressure, 2),
                'average_temperature': round(avg_temperature, 2),
                'equipment_type_distribution': type_distribution
            }
            
            return Response(summary, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    except Exception as e:
        return Response({'error': f'Server error: {str(e)}'}, 
                      status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@authentication_classes([BasicAuthentication])
@permission_classes([IsAuthenticated])
def get_summary(request):
    try:
        latest = DatasetHistory.objects.first()
        if not latest:
            return Response({'error': 'No data available'}, 
                          status=status.HTTP_404_NOT_FOUND)
        
        summary = {
            'total_equipment_count': latest.total_count,
            'average_flowrate': round(latest.avg_flowrate, 2),
            'average_pressure': round(latest.avg_pressure, 2),
            'average_temperature': round(latest.avg_temperature, 2),
            'equipment_type_distribution': latest.type_distribution
        }
        
        return Response(summary)
    
    except Exception as e:
        return Response({'error': f'Server error: {str(e)}'}, 
                      status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@authentication_classes([BasicAuthentication])
@permission_classes([IsAuthenticated])
def get_history(request):
    try:
        history = DatasetHistory.objects.all()[:5]
        serializer = DatasetHistorySerializer(history, many=True)
        return Response(serializer.data)
    
    except Exception as e:
        return Response({'error': f'Server error: {str(e)}'}, 
                      status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@authentication_classes([BasicAuthentication])
@permission_classes([IsAuthenticated])
def generate_report(request, id):
    try:
        history = get_object_or_404(DatasetHistory, id=id)
        
        # Create PDF
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter
        
        # Define colors
        header_color = (0.2, 0.4, 0.8)
        text_color = (0.2, 0.2, 0.2)
        light_gray = (0.9, 0.9, 0.9)
        border_color = (0.7, 0.7, 0.7)
        
        # Header background
        p.setFillColorRGB(*header_color)
        p.rect(0, height - 100, width, 100, fill=True, stroke=False)
        
        # Title
        p.setFillColorRGB(1, 1, 1)
        p.setFont("Helvetica-Bold", 20)
        title_text = "Chemical Equipment Analysis Report"
        title_width = p.stringWidth(title_text, "Helvetica-Bold", 20)
        p.drawString((width - title_width) / 2, height - 50, title_text)
        
        # Report info
        p.setFillColorRGB(*text_color)
        p.setFont("Helvetica", 11)
        p.drawString(50, height - 130, f"Report ID: {history.id}")
        p.drawString(50, height - 150, f"Generated: {history.upload_time.strftime('%Y-%m-%d %H:%M:%S')}")
        p.drawString(50, height - 170, f"Dataset: {history.filename}")
        
        # Section 1: Summary Statistics
        p.setFillColorRGB(*light_gray)
        p.rect(50, height - 220, width - 100, 30, fill=True, stroke=True)
        p.setFillColorRGB(*text_color)
        p.setFont("Helvetica-Bold", 14)
        p.drawString(60, height - 205, "Summary Statistics")
        
        # Summary table
        summary_data = [
            ("Total Equipment Count", str(history.total_count)),
            ("Average Flowrate", f"{history.avg_flowrate:.2f}"),
            ("Average Pressure", f"{history.avg_pressure:.2f}"),
            ("Average Temperature", f"{history.avg_temperature:.2f}")
        ]
        
        # Table headers
        table_y = height - 260
        p.setFillColorRGB(*header_color)
        p.rect(50, table_y, 200, 25, fill=True, stroke=True)
        p.rect(250, table_y, 150, 25, fill=True, stroke=True)
        p.setFillColorRGB(1, 1, 1)
        p.setFont("Helvetica-Bold", 11)
        p.drawString(60, table_y + 8, "Parameter")
        p.drawString(260, table_y + 8, "Value")
        
        # Table rows
        p.setFillColorRGB(*text_color)
        p.setFont("Helvetica", 10)
        for i, (param, value) in enumerate(summary_data):
            row_y = table_y - 25 - (i * 20)
            # Alternate row colors
            if i % 2 == 0:
                p.setFillColorRGB(0.98, 0.98, 0.98)
                p.rect(50, row_y, 200, 20, fill=True, stroke=True)
                p.rect(250, row_y, 150, 20, fill=True, stroke=True)
            else:
                p.setFillColorRGB(1, 1, 1)
                p.rect(50, row_y, 200, 20, fill=True, stroke=True)
                p.rect(250, row_y, 150, 20, fill=True, stroke=True)
            
            p.setFillColorRGB(*text_color)
            p.drawString(60, row_y + 5, param)
            p.drawString(260, row_y + 5, value)
        
        # Section 2: Equipment Type Distribution
        section_y = height - 380
        p.setFillColorRGB(*light_gray)
        p.rect(50, section_y, width - 100, 30, fill=True, stroke=True)
        p.setFillColorRGB(*text_color)
        p.setFont("Helvetica-Bold", 14)
        p.drawString(60, section_y + 8, "Equipment Type Distribution")
        
        # Distribution table
        dist_table_y = section_y - 40
        
        # Table headers
        p.setFillColorRGB(*header_color)
        p.rect(50, dist_table_y, 200, 25, fill=True, stroke=True)
        p.rect(250, dist_table_y, 150, 25, fill=True, stroke=True)
        p.setFillColorRGB(1, 1, 1)
        p.setFont("Helvetica-Bold", 11)
        p.drawString(60, dist_table_y + 8, "Equipment Type")
        p.drawString(260, dist_table_y + 8, "Count")
        
        # Distribution rows
        p.setFillColorRGB(*text_color)
        p.setFont("Helvetica", 10)
        for i, (equipment_type, count) in enumerate(history.type_distribution.items()):
            row_y = dist_table_y - 25 - (i * 20)
            # Alternate row colors
            if i % 2 == 0:
                p.setFillColorRGB(0.98, 0.98, 0.98)
                p.rect(50, row_y, 200, 20, fill=True, stroke=True)
                p.rect(250, row_y, 150, 20, fill=True, stroke=True)
            else:
                p.setFillColorRGB(1, 1, 1)
                p.rect(50, row_y, 200, 20, fill=True, stroke=True)
                p.rect(250, row_y, 150, 20, fill=True, stroke=True)
            
            p.setFillColorRGB(*text_color)
            p.drawString(60, row_y + 5, equipment_type)
            p.drawString(260, row_y + 5, str(count))
        
        # Add a simple bar chart
        if history.type_distribution:
            chart_y = section_y - 200
            p.setFillColorRGB(*text_color)
            p.setFont("Helvetica-Bold", 12)
            p.drawString(50, chart_y, "Visual Distribution:")
            
            # Simple bar chart
            chart_x = 50
            chart_base_y = chart_y - 80
            chart_width = 350
            chart_height = 60
            bar_width = chart_width / len(history.type_distribution)
            
            max_count = max(history.type_distribution.values()) if history.type_distribution else 1
            
            colors = [(0.2, 0.4, 0.8), (0.8, 0.2, 0.2), (0.2, 0.8, 0.4), (0.8, 0.6, 0.2), (0.6, 0.2, 0.8)]
            
            for i, (equipment_type, count) in enumerate(history.type_distribution.items()):
                bar_height = (count / max_count) * chart_height
                color = colors[i % len(colors)]
                p.setFillColorRGB(*color)
                p.rect(chart_x + i * bar_width, chart_base_y, bar_width - 5, bar_height, fill=True, stroke=False)
                
                # Labels
                p.setFillColorRGB(*text_color)
                p.setFont("Helvetica", 8)
                p.drawString(chart_x + i * bar_width + 2, chart_base_y - 12, equipment_type[:10])
                p.drawString(chart_x + i * bar_width + 2, chart_base_y + bar_height + 3, str(count))
        
        # Footer
        p.setFillColorRGB(0.5, 0.5, 0.5)
        p.setFont("Helvetica", 9)
        footer_text = "Generated by Chemical Equipment Parameter Visualizer"
        p.drawString((width - p.stringWidth(footer_text, "Helvetica", 9)) / 2, 30, footer_text)
        
        p.showPage()
        p.save()
        
        buffer.seek(0)
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="equipment_report_{id}.pdf"'
        return response
    
    except Exception as e:
        return Response({'error': f'Server error: {str(e)}'}, 
                      status=status.HTTP_500_INTERNAL_SERVER_ERROR)
