// Cache implementation with expiration
class DataCache {
    constructor() {
        this.cache = new Map();
        this.defaultTTL = 5 * 60 * 1000; // 5 minutes default TTL
    }

    set(key, data, ttl = this.defaultTTL) {
        const expiresAt = Date.now() + ttl;
        this.cache.set(key, { data, expiresAt });
        return data;
    }

    get(key) {
        const item = this.cache.get(key);
        if (!item) return null;
        
        if (Date.now() > item.expiresAt) {
            this.cache.delete(key);
            return null;
        }
        
        return item.data;
    }

    clear() {
        this.cache.clear();
    }
}

// Internal notification function
function internalShowNotification(message, type = 'info') {
    console.log(`[${type.toUpperCase()}] ${message}`);
    
    // Try to use window.showNotification if available
    if (typeof window.showNotification === 'function') {
        window.showNotification(message, type);
        return;
    }
    
    // Fallback to alert for errors
    if (type === 'error') {
        alert(message);
    }
}

// Export functionality
export const exportUtils = {
    exportAsPNG: (chart, filename = 'chart-export') => {
        if (!chart) return;
        chart.dataURI({
            scale: 2,
            quality: 1
        }).then(uri => {
            const link = document.createElement('a');
            link.download = `${filename}-${new Date().toISOString().slice(0, 10)}.png`;
            link.href = uri;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        }).catch(error => {
            console.error('Error exporting as PNG:', error);
            internalShowNotification('Error exporting chart as PNG', 'error');
        });
    },

    exportAsPDF: (chart, title = 'Chart Export', filename = 'chart-export') => {
        if (!chart || !window.jspdf) {
            console.error('jsPDF not loaded');
            return;
        }

        chart.dataURI({
            scale: 2,
            quality: 1
        }).then(uri => {
            const { jsPDF } = window.jspdf;
            const pdf = new jsPDF('landscape');
            const imgProps = pdf.getImageProperties(uri);
            const pdfWidth = pdf.internal.pageSize.getWidth() - 20;
            const pdfHeight = (imgProps.height * pdfWidth) / imgProps.width;
            
            pdf.setFontSize(16);
            pdf.text(title, 15, 15);
            pdf.setFontSize(10);
            pdf.text(`Generated on: ${new Date().toLocaleString()}`, 15, 22);
            
            pdf.addImage(uri, 'PNG', 10, 30, pdfWidth, pdfHeight);
            pdf.save(`${filename}-${new Date().toISOString().slice(0, 10)}.pdf`);
        }).catch(error => {
            console.error('Error exporting as PDF:', error);
            internalShowNotification('Error exporting as PDF', 'error');
        });
    },

    exportAsCSV: (data, filename = 'data-export') => {
        if (!data || !Array.isArray(data)) {
            internalShowNotification('No data available to export', 'error');
            return;
        }
        
        try {
            let csvContent = '';
            const headers = Object.keys(data[0] || {});
            
            // Add BOM for UTF-8 with Excel support
            csvContent = '\uFEFF';
            
            // Add header row
            csvContent += headers.join(',') + '\n';
            
            // Add data rows
            data.forEach(item => {
                const row = headers.map(header => {
                    const value = item[header];
                    // Handle nested objects and arrays
                    if (typeof value === 'object' && value !== null) {
                        return `"${JSON.stringify(value).replace(/"/g, '""')}"`;
                    }
                    return `"${String(value || '').replace(/"/g, '""')}"`;
                });
                csvContent += row.join(',') + '\n';
            });
            
            // Create download link
            const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
            const url = URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.setAttribute('href', url);
            link.setAttribute('download', `${filename}-${new Date().toISOString().slice(0, 10)}.csv`);
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        } catch (error) {
            console.error('Error exporting as CSV:', error);
            internalShowNotification('Error exporting data as CSV', 'error');
        }
    },

    exportAsExcel: (data, filename = 'data-export') => {
        if (!data || !Array.isArray(data) || !window.XLSX) {
            internalShowNotification('Export to Excel is not available', 'error');
            return;
        }

        try {
            // Create a new workbook
            const wb = XLSX.utils.book_new();
            
            // Convert data to worksheet
            const ws = XLSX.utils.json_to_sheet(data);
            
            // Add worksheet to workbook
            XLSX.utils.book_append_sheet(wb, ws, 'Migration Data');
            
            // Generate Excel file
            XLSX.writeFile(wb, `${filename}-${new Date().toISOString().slice(0, 10)}.xlsx`);
        } catch (error) {
            console.error('Error exporting as Excel:', error);
            internalShowNotification('Error exporting to Excel', 'error');
        }
    },
    showNotification: internalShowNotification
};

// Responsive utilities
export const responsiveUtils = {
    isMobile: () => window.innerWidth < 768,
    
    setupResponsiveCharts: (charts) => {
        const updateCharts = () => {
            const isMobile = responsiveUtils.isMobile();
            const fontSize = isMobile ? 12 : 14;
            const legendPosition = isMobile ? 'bottom' : 'right';
            
            charts.forEach(chart => {
                if (chart) {
                    chart.updateOptions({
                        chart: {
                            toolbar: {
                                show: !isMobile
                            }
                        },
                        xaxis: {
                            labels: {
                                style: {
                                    fontSize: `${fontSize}px`
                                }
                            }
                        },
                        yaxis: {
                            labels: {
                                style: {
                                    fontSize: `${fontSize}px`
                                }
                            }
                        },
                        legend: {
                            position: legendPosition,
                            fontSize: `${fontSize}px`
                        },
                        dataLabels: {
                            style: {
                                fontSize: isMobile ? '10px' : '12px'
                            }
                        }
                    });
                }
            });
        };
        
        // Initial setup
        updateCharts();
        
        // Update on window resize with debounce
        let resizeTimer;
        window.addEventListener('resize', () => {
            clearTimeout(resizeTimer);
            resizeTimer = setTimeout(updateCharts, 250);
        });
    }
};

// Data transformation utilities
export const dataUtils = {
    processChartData: (rawData, year) => {
        if (!rawData) return null;
        
        // Process data for different chart types
        return {
            monthlyActivity: {
                categories: rawData.months,
                series: [
                    {
                        name: 'Migration Activity',
                        data: rawData.monthly_activity.migration,
                        type: 'area'
                    },
                    {
                        name: 'Carbon Emissions',
                        data: rawData.monthly_activity.emissions,
                        type: 'line'
                    }
                ]
            },
            speedAltitude: {
                categories: rawData.months,
                series: [
                    {
                        name: 'Speed (km/h)',
                        data: rawData.speed_altitude.speed_kmh,
                        type: 'column'
                    },
                    {
                        name: 'Altitude (m)',
                        data: rawData.speed_altitude.altitude_m,
                        type: 'line'
                    }
                ]
            },
            // Add more processed data formats as needed
            heatmap: rawData.correlation_heatmap,
            species: rawData.species_distribution
        };
    },
    
    // Add more data processing functions as needed
};

// Animation utilities
export const animationUtils = {
    fadeIn: (element, duration = 300) => {
        element.style.opacity = '0';
        element.style.display = 'block';
        
        let start = null;
        
        function step(timestamp) {
            if (!start) start = timestamp;
            const progress = timestamp - start;
            const opacity = Math.min(progress / duration, 1);
            
            element.style.opacity = opacity;
            
            if (progress < duration) {
                window.requestAnimationFrame(step);
            }
        }
        
        window.requestAnimationFrame(step);
    },
    
    fadeOut: (element, duration = 300) => {
        let start = null;
        
        function step(timestamp) {
            if (!start) start = timestamp;
            const progress = timestamp - start;
            const opacity = Math.max(1 - progress / duration, 0);
            
            element.style.opacity = opacity;
            
            if (progress < duration) {
                window.requestAnimationFrame(step);
            } else {
                element.style.display = 'none';
                element.style.opacity = '1';
            }
        }
        
        window.requestAnimationFrame(step);
    }
};
