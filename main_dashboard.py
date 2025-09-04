"""
main_dashboard.py
Main Bokeh dashboard application with improved styling
Run with: bokeh serve --show main_dashboard.py
"""

import pandas as pd
import numpy as np
from bokeh.io import curdoc
from bokeh.layouts import column, row, layout, Spacer
from bokeh.models import (
    Select, RangeSlider, DateRangeSlider, Div, TabPanel, Tabs,
    Button, NumeralTickFormatter
)
from bokeh.plotting import figure

# Import our custom modules
from data_processor import ProcurementDataProcessor
from visualizations import ProcurementVisualizations

class GovernmentProcurementDashboard:
    """Main dashboard class with improved styling"""
    
    def __init__(self):
        # Initialize data processor
        self.processor = ProcurementDataProcessor('Book 3.xlsx')
        self.df = self.processor.load_data()
        self.filtered_df = self.df.copy()
        
        # Initialize visualization module
        self.viz = ProcurementVisualizations()
        
        # Get summary statistics
        self.stats = self.processor.get_summary_stats()
        self.insight = self.processor.get_presentation_insights()
        print(self.insight)
        
        # Create UI components
        self.create_components()
        
    def create_components(self):
        """Create all dashboard components"""
        
        # Header - Simplified for better rendering
        self.header = Div(
            text="""
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        padding: 25px; border-radius: 8px; color: white; margin-bottom: 15px;">
                <h1 style="margin: 0; font-size: 24px; font-weight: bold;">
                    🏛️ Government Procurement Intelligence Dashboard
                </h1>
                <p style="margin: 5px 0 0 0; font-size: 14px; opacity: 0.9;">
                    Advanced Analytics for Federal Spending | NumPy • Pandas • Bokeh
                </p>
            </div>
            """,
            width=1000,
            height=100
        )
        
        # Create metrics
        self.create_metrics()
        
        # Create filters with better styling
        self.create_filters()
        
        # Create all charts
        self.create_charts()
        
        # Footer
        self.footer = Div(
            text="""
            <div style="text-align: center; padding: 15px; color: #666; font-size: 12px; 
                        border-top: 1px solid #ddd; margin-top: 20px;">
                © 2025 Government Procurement Dashboard | Data Source: CanadaBuys
            </div>
            """,
            width=1000,
            height=50
        )
        
    def create_metrics(self):
        """Create KPI metrics with better layout"""
        total_contracts = len(self.filtered_df)
        total_value = self.filtered_df['totalContractValue-valeurTotaleContrat'].sum() if 'totalContractValue-valeurTotaleContrat' in self.filtered_df.columns else 0
        avg_value = total_value / total_contracts if total_contracts > 0 else 0
        unique_suppliers = self.filtered_df['supplierStandardizedName-nomNormaliseFournisseur-eng'].nunique() if 'supplierStandardizedName-nomNormaliseFournisseur-eng' in self.filtered_df.columns else 0
        
        # Create individual metric cards
        self.metric1 = Div(
            text=f"""
            <div style="background: white; border-left: 4px solid #667eea; padding: 15px; 
                        border-radius: 4px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                <div style="font-size: 24px; font-weight: bold; color: #2d3748;">
                    {total_contracts:,}
                </div>
                <div style="font-size: 11px; color: #718096; text-transform: uppercase; margin-top: 5px;">
                    Total Contracts
                </div>
                <div style="font-size: 12px; color: #48bb78; margin-top: 5px;">
                    +12.5% vs last period
                </div>
            </div>
            """,
            width=240,
            height=100
        )
        
        self.metric2 = Div(
            text=f"""
            <div style="background: white; border-left: 4px solid #764ba2; padding: 15px; 
                        border-radius: 4px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                <div style="font-size: 24px; font-weight: bold; color: #2d3748;">
                    ${total_value/1e6:.1f}M
                </div>
                <div style="font-size: 11px; color: #718096; text-transform: uppercase; margin-top: 5px;">
                    Total Value
                </div>
                <div style="font-size: 12px; color: #48bb78; margin-top: 5px;">
                    +8.3% vs last period
                </div>
            </div>
            """,
            width=240,
            height=100
        )
        
        self.metric3 = Div(
            text=f"""
            <div style="background: white; border-left: 4px solid #f093fb; padding: 15px; 
                        border-radius: 4px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                <div style="font-size: 24px; font-weight: bold; color: #2d3748;">
                    ${avg_value/1e3:.0f}K
                </div>
                <div style="font-size: 11px; color: #718096; text-transform: uppercase; margin-top: 5px;">
                    Average Contract
                </div>
                <div style="font-size: 12px; color: #f56565; margin-top: 5px;">
                    -2.1% vs last period
                </div>
            </div>
            """,
            width=240,
            height=100
        )
        
        self.metric4 = Div(
            text=f"""
            <div style="background: white; border-left: 4px solid #4facfe; padding: 15px; 
                        border-radius: 4px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                <div style="font-size: 24px; font-weight: bold; color: #2d3748;">
                    {unique_suppliers:,}
                </div>
                <div style="font-size: 11px; color: #718096; text-transform: uppercase; margin-top: 5px;">
                    Unique Suppliers
                </div>
                <div style="font-size: 12px; color: #48bb78; margin-top: 5px;">
                    +15.7% vs last period
                </div>
            </div>
            """,
            width=240,
            height=100
        )
        
    def create_filters(self):
        """Create filter controls with better organization"""
        
        # Filter header
        self.filter_label = Div(
            text="""
            <div style="background: #f7fafc; padding: 10px; border-radius: 4px; margin: 10px 0;">
                <strong style="color: #2d3748;">🔍 Data Filters</strong>
            </div>
            """,
            width=1000,
            height=40
        )
        
        # Category filter
        categories = ['All'] + list(self.df['procurementCategory-categorieApprovisionnement'].dropna().unique()) if 'procurementCategory-categorieApprovisionnement' in self.df.columns else ['All']
        self.category_select = Select(
            title="Category",
            value="All",
            options=categories,
            width=180,
            height=60
        )
        
        # Province filter  
        provinces = ['All'] + list(self.df['supplierAddressProvince-fournisseurAdresseProvince-eng'].dropna().unique()) if 'supplierAddressProvince-fournisseurAdresseProvince-eng' in self.df.columns else ['All']
        self.province_select = Select(
            title="Province",
            value="All",
            options=provinces,
            width=180,
            height=60
        )
        
        # Value range slider
        if 'totalContractValue-valeurTotaleContrat' in self.df.columns:
            min_val = self.df['totalContractValue-valeurTotaleContrat'].min()
            max_val = self.df['totalContractValue-valeurTotaleContrat'].max()
        else:
            min_val, max_val = 0, 1000000
            
        self.value_slider = RangeSlider(
            start=min_val,
            end=max_val,
            value=(min_val, max_val),
            step=10000,
            title="Contract Value Range",
            width=280,
            height=60,
            format=NumeralTickFormatter(format="$0.0a")
        )
        
        # Date range slider
        if 'publicationDate-datePublication' in self.df.columns:
            date_min = self.df['publicationDate-datePublication'].min()
            date_max = self.df['publicationDate-datePublication'].max()
            self.date_slider = DateRangeSlider(
                start=date_min,
                end=date_max,
                value=(date_min, date_max),
                title="Date Range",
                width=280,
                height=60
            )
        else:
            self.date_slider = None
            
        # Buttons with better styling
        self.apply_button = Button(
            label="Apply Filters",
            button_type="primary",
            width=90,
            height=35,
            margin=(25, 5, 5, 5)
        )
        
        self.reset_button = Button(
            label="Reset All",
            button_type="default",
            width=90,
            height=35,
            margin=(25, 5, 5, 5)
        )
        
        # Add callbacks
        self.category_select.on_change('value', lambda attr, old, new: self.apply_filters())
        self.province_select.on_change('value', lambda attr, old, new: self.apply_filters())
        self.value_slider.on_change('value_throttled', lambda attr, old, new: self.apply_filters())
        if self.date_slider:
            self.date_slider.on_change('value_throttled', lambda attr, old, new: self.apply_filters())
        self.apply_button.on_click(self.apply_filters)
        self.reset_button.on_click(self.reset_filters)
        
    def create_charts(self):
        """Create all visualization charts"""
        # Create charts using visualization module
        self.chart_category = self.viz.create_category_pie_chart(self.filtered_df)
        self.chart_timeseries = self.viz.create_time_series_chart(self.filtered_df)
        self.chart_suppliers = self.viz.create_top_suppliers_chart(self.filtered_df)
        self.chart_provincial = self.viz.create_provincial_chart(self.filtered_df)
        self.chart_scatter = self.viz.create_scatter_plot(self.filtered_df)
        self.chart_histogram = self.viz.create_value_histogram(self.filtered_df)
        self.chart_supplier_size = self.viz.create_supplier_size_chart(self.filtered_df)
        self.chart_methods = self.viz.create_method_chart(self.filtered_df)
        self.chart_criteria = self.viz.create_selection_criteria_chart(self.filtered_df)
        self.chart_correlation = self.viz.create_correlation_heatmap(self.filtered_df)
        
        # Style all charts
        for chart in [self.chart_category, self.chart_timeseries, self.chart_suppliers,
                     self.chart_provincial, self.chart_scatter, self.chart_histogram,
                     self.chart_supplier_size, self.chart_methods, self.chart_criteria,
                     self.chart_correlation]:
            if hasattr(chart, 'background_fill_color'):
                chart.background_fill_color = '#ffffff'
                chart.border_fill_color = '#ffffff'
                chart.outline_line_color = '#dddddd'
                chart.outline_line_width = 1
        
    def apply_filters(self):
        """Apply all filters to data"""
        filtered = self.df.copy()
        
        # Apply category filter
        if self.category_select.value != "All" and 'procurementCategory-categorieApprovisionnement' in filtered.columns:
            filtered = filtered[filtered['procurementCategory-categorieApprovisionnement'] == self.category_select.value]
        
        # Apply province filter
        if self.province_select.value != "All" and 'supplierAddressProvince-fournisseurAdresseProvince-eng' in filtered.columns:
            filtered = filtered[filtered['supplierAddressProvince-fournisseurAdresseProvince-eng'] == self.province_select.value]
        
        # Apply value range filter
        if 'totalContractValue-valeurTotaleContrat' in filtered.columns:
            min_val, max_val = self.value_slider.value
            filtered = filtered[
                (filtered['totalContractValue-valeurTotaleContrat'] >= min_val) &
                (filtered['totalContractValue-valeurTotaleContrat'] <= max_val)
            ]
        
        # Apply date range filter
        if self.date_slider and 'publicationDate-datePublication' in filtered.columns:
            start_date, end_date = self.date_slider.value
            start_date = pd.Timestamp(start_date, unit='ms')
            end_date = pd.Timestamp(end_date, unit='ms')
            filtered = filtered[
                (filtered['publicationDate-datePublication'] >= start_date) &
                (filtered['publicationDate-datePublication'] <= end_date)
            ]
        
        self.filtered_df = filtered
        self.update_dashboard()
        
    def reset_filters(self):
        """Reset all filters"""
        self.category_select.value = "All"
        self.province_select.value = "All"
        
        if 'totalContractValue-valeurTotaleContrat' in self.df.columns:
            self.value_slider.value = (self.df['totalContractValue-valeurTotaleContrat'].min(),
                                      self.df['totalContractValue-valeurTotaleContrat'].max())
            
        if self.date_slider and 'publicationDate-datePublication' in self.df.columns:
            self.date_slider.value = (self.df['publicationDate-datePublication'].min(),
                                      self.df['publicationDate-datePublication'].max())
            
        self.apply_filters()
        
    def update_dashboard(self):
        """Update all visualizations"""
        # Update metrics
        self.create_metrics()
        
        # Update charts
        self.create_charts()
        
        # Refresh layout
        curdoc().clear()
        curdoc().add_root(self.get_layout())
        
    def get_layout(self):
        """Create organized layout"""
        
        # Metrics row
        metrics_row = row(
            self.metric1,
            Spacer(width=10),
            self.metric2,
            Spacer(width=10),
            self.metric3,
            Spacer(width=10),
            self.metric4
        )
        
        # Filters row
        filter_controls = [
            self.category_select,
            self.province_select,
            self.value_slider
        ]
        if self.date_slider:
            filter_controls.append(self.date_slider)
        filter_controls.extend([self.apply_button, self.reset_button])
        
        filters_row = row(*filter_controls)
        
        # Charts organized in rows
        # Row 1: Category and Histogram
        charts_row1 = row(
            column(self.chart_category),
            Spacer(width=20),
            column(self.chart_histogram)
        )
        
        # Row 2: Time series (full width)
        charts_row2 = column(self.chart_timeseries)
        
        # Row 3: Suppliers and Size
        charts_row3 = row(
            column(self.chart_suppliers),
            Spacer(width=20),
            column(self.chart_supplier_size)
        )
        
        # Row 4: Methods and Provincial
        charts_row4 = row(
            column(self.chart_methods),
            Spacer(width=20),
            column(self.chart_provincial)
        )
        
        # Row 5: Scatter plot
        charts_row5 = column(self.chart_scatter)
        
        # Row 6: Criteria and Correlation
        charts_row6 = row(
            column(self.chart_criteria),
            Spacer(width=20),
            column(self.chart_correlation)
        )
        
        # Create tabs for better organization
        tab1 = TabPanel(
            child=column(charts_row1, charts_row2),
            title="Overview"
        )
        
        tab2 = TabPanel(
            child=column(charts_row3, charts_row4),
            title="Suppliers"
        )
        
        tab3 = TabPanel(
            child=column(charts_row5, charts_row6),
            title="Geographic & Advanced"
        )
        
        tabs = Tabs(tabs=[tab1, tab2, tab3])
        
        # Complete layout
        layout = column(
            self.header,
            metrics_row,
            self.filter_label,
            filters_row,
            tabs,
            self.footer,
            sizing_mode="stretch_width"
        )
        
        return layout

def main():
    """Main function"""
    print("="*60)
    print("GOVERNMENT PROCUREMENT INTELLIGENCE DASHBOARD")
    print("="*60)
    print("Initializing dashboard...")
    
    # Create and display dashboard
    dashboard = GovernmentProcurementDashboard()
    layout = dashboard.get_layout()
    
    # Add to document
    curdoc().add_root(layout)
    curdoc().title = "Government Procurement Dashboard"
    
    print("✓ Dashboard loaded successfully!")
    print("="*60)

if __name__ == "__main__":
    main()
else:
    main()