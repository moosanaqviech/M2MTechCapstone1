"""
visualizations.py
All Bokeh visualization components
"""

import numpy as np
import pandas as pd
from bokeh.plotting import figure
from bokeh.models import (
    ColumnDataSource, HoverTool, LinearColorMapper, ColorBar,
    NumeralTickFormatter, DatetimeTickFormatter, Range1d, LinearAxis
)
from bokeh.palettes import Category20, Spectral11, Viridis256, RdYlBu11
from bokeh.transform import cumsum, factor_cmap, transform
from math import pi

class ProcurementVisualizations:
    """Creates all Bokeh visualizations for the dashboard"""
    
    def __init__(self):
        self.colors = {
            'primary': '#667eea',
            'secondary': '#764ba2',
            'success': '#48bb78',
            'danger': '#f56565',
            'warning': '#ed8936',
            'info': '#4299e1'
        }
        
    def create_category_pie_chart(self, data):
        """Create procurement category pie/donut chart"""
        if data is None or len(data) == 0:
            return self.create_empty_chart("No data available for category distribution")
            
        # Group by category
        category_stats = data.groupby('procurementCategory-categorieApprovisionnement').agg({
            'totalContractValue-valeurTotaleContrat': ['count', 'sum']
        }).reset_index()
        category_stats.columns = ['category', 'count', 'total_value']
        
        # Calculate angles for pie chart
        category_stats['angle'] = category_stats['count'] / category_stats['count'].sum() * 2 * pi
        category_stats['percentage'] = (category_stats['count'] / category_stats['count'].sum() * 100).round(1)
        
        # Assign colors
        colors = Category20[20][:len(category_stats)]
        category_stats['color'] = colors
        
        source = ColumnDataSource(category_stats)
        
        p = figure(
            height=350, 
            width=400,
            title="Procurement by Category",
            toolbar_location=None,
            tools="hover",
            tooltips=[
                ("Category", "@category"),
                ("Contracts", "@count"),
                ("Percentage", "@percentage%"),
                ("Total Value", "$@total_value{0,0}")
            ],
            x_range=(-0.5, 1.0)
        )
        
        # Create donut chart
        p.annular_wedge(
            x=0, y=1, 
            inner_radius=0.15,
            outer_radius=0.35,
            start_angle=cumsum('angle', include_zero=True),
            end_angle=cumsum('angle'),
            line_color="white",
            fill_color='color',
            legend_field='category',
            source=source
        )
        
        p.axis.axis_label = None
        p.axis.visible = False
        p.grid.grid_line_color = None
        p.legend.label_text_font_size = "11px"
        
        return p
    
    def create_time_series_chart(self, data):
        """Create time series line chart with trend"""
        if data is None or len(data) == 0:
            return self.create_empty_chart("No data available for time series")
            
        # Group by month
        monthly = data.groupby('year_month').agg({
            'totalContractValue-valeurTotaleContrat': ['count', 'sum', 'mean']
        }).reset_index()
        monthly.columns = ['period', 'count', 'total_value', 'avg_value']
        monthly['period_str'] = monthly['period'].astype(str)
        
        if len(monthly) == 0:
            return self.create_empty_chart("No monthly data available")
            
        # Convert to datetime for x-axis
        x_dates = pd.to_datetime(monthly['period_str']).tolist()
        
        p = figure(
            x_axis_type="datetime",
            height=350,
            width=800,
            title="Monthly Procurement Trends",
            tools="pan,wheel_zoom,box_zoom,reset,save"
        )
        
        # Add contract count line
        p.line(x_dates, monthly['count'].values, 
               legend_label="Contract Count", 
               line_width=2, 
               color=self.colors['primary'])
        p.scatter(x_dates, monthly['count'].values, 
                 size=8, 
                 color=self.colors['primary'],
                 alpha=0.5)
        
        # Add total value on secondary axis if values exist
        if monthly['total_value'].sum() > 0:
            max_value = monthly['total_value'].max()
            p.extra_y_ranges = {"value": Range1d(start=0, end=max_value*1.1)}
            
            # Scale values to millions
            value_millions = monthly['total_value'].values / 1e6
            
            p.line(x_dates, value_millions, 
                   legend_label="Total Value ($M)", 
                   line_width=2, 
                   color=self.colors['danger'],
                   y_range_name="value")
            
            # Add secondary y-axis
            p.add_layout(LinearAxis(
                y_range_name="value",
                axis_label="Total Value ($M)",
                formatter=NumeralTickFormatter(format="$0,0")
            ), 'right')
        
        # Add trend line using NumPy polynomial fitting
        if len(monthly) > 2:
            x_numeric = np.arange(len(monthly))
            y_values = monthly['count'].values
            
            # Fit polynomial of degree 2
            coeffs = np.polyfit(x_numeric, y_values, 2)
            trend_y = np.polyval(coeffs, x_numeric)
            
            p.line(x_dates, trend_y, 
                   legend_label="Trend", 
                   line_width=2, 
                   color=self.colors['success'],
                   line_dash='dashed',
                   alpha=0.7)
        
        p.xaxis.formatter = DatetimeTickFormatter(months="%b %Y")
        p.legend.location = "top_left"
        p.legend.click_policy = "hide"
        p.yaxis.axis_label = "Contract Count"
        
        return p
    
    def create_top_suppliers_chart(self, data, top_n=10):
        """Create horizontal bar chart for top suppliers"""
        if data is None or len(data) == 0:
            return self.create_empty_chart("No supplier data available")
            
        # Aggregate by supplier
        supplier_values = data.groupby('supplierStandardizedName-nomNormaliseFournisseur-eng').agg({
            'totalContractValue-valeurTotaleContrat': 'sum'
        }).reset_index()
        supplier_values.columns = ['supplier', 'total_value']
        
        # Get top N suppliers
        top_suppliers = supplier_values.nlargest(top_n, 'total_value')
        
        if len(top_suppliers) == 0:
            return self.create_empty_chart("No supplier data available")
            
        # Sort for display (smallest to largest for horizontal bar)
        top_suppliers = top_suppliers.sort_values('total_value')
        
        source = ColumnDataSource(top_suppliers)
        
        p = figure(
            y_range=top_suppliers['supplier'].tolist(),
            height=350,
            width=500,
            title=f"Top {top_n} Suppliers by Contract Value",
            toolbar_location=None,
            tools=""
        )
        
        p.hbar(
            y='supplier',
            right='total_value',
            height=0.7,
            color=self.colors['secondary'],
            alpha=0.8,
            source=source
        )
        
        hover = HoverTool(
            tooltips=[
                ("Supplier", "@supplier"),
                ("Total Value", "$@total_value{0,0}")
            ]
        )
        p.add_tools(hover)
        
        p.xaxis.formatter = NumeralTickFormatter(format="$0,0")
        p.xgrid.grid_line_color = None
        
        return p
    
    def create_provincial_chart(self, data):
        """Create provincial distribution chart"""
        if data is None or len(data) == 0:
            return self.create_empty_chart("No provincial data available")
            
        # Aggregate by province
        provincial = data.groupby('supplierAddressProvince-fournisseurAdresseProvince-eng').agg({
            'totalContractValue-valeurTotaleContrat': ['count', 'sum', 'mean']
        }).reset_index()
        provincial.columns = ['province', 'count', 'total_value', 'avg_value']
        
        # Sort by count
        provincial = provincial.sort_values('count', ascending=False).head(10)
        
        source = ColumnDataSource(provincial)
        
        p = figure(
            x_range=provincial['province'].tolist(),
            height=350,
            width=600,
            title="Provincial Distribution of Contracts",
            toolbar_location=None,
            tools=""
        )
        
        # Use color mapping based on value
        p.vbar(
            x='province',
            top='count',
            width=0.8,
            color=factor_cmap('province', palette=Spectral11, factors=provincial['province'].tolist()),
            source=source
        )
        
        hover = HoverTool(
            tooltips=[
                ("Province", "@province"),
                ("Contracts", "@count"),
                ("Total Value", "$@total_value{0,0}"),
                ("Avg Value", "$@avg_value{0,0}")
            ]
        )
        p.add_tools(hover)
        
        p.xaxis.major_label_orientation = pi/4
        p.yaxis.axis_label = "Number of Contracts"
        
        return p
    
    def create_scatter_plot(self, data):
        """Create scatter plot of contract value vs duration"""
        if data is None or len(data) == 0:
            return self.create_empty_chart("No data available for scatter plot")
            
        # Filter valid data
        scatter_df = data[
            (data['duration_days'] > 0) & 
            (data['totalContractValue-valeurTotaleContrat'] > 0)
        ].copy()
        
        if len(scatter_df) == 0:
            return self.create_empty_chart("No valid duration/value data")
            
        # Use log scale for values
        scatter_df['log_value'] = np.log10(scatter_df['totalContractValue-valeurTotaleContrat'])
        
        # Color by category
        categories = scatter_df['procurementCategory-categorieApprovisionnement'].unique()
        colors = Category20[20][:len(categories)]
        color_map = dict(zip(categories, colors))
        scatter_df['color'] = scatter_df['procurementCategory-categorieApprovisionnement'].map(color_map)
        
        source = ColumnDataSource(scatter_df)
        
        p = figure(
            height=400,
            width=800,
            title="Contract Value vs Duration Analysis",
            tools="pan,wheel_zoom,box_select,reset,save",
            x_axis_label="Duration (days)",
            y_axis_label="Contract Value (log scale)"
        )
        
        p.scatter(
            'duration_days',
            'log_value',
            source=source,
            size=8,
            color='color',
            alpha=0.6,
            legend_group='procurementCategory-categorieApprovisionnement'
        )
        
        hover = HoverTool(
            tooltips=[
                ("Duration", "@duration_days days"),
                ("Value", "$@{totalContractValue-valeurTotaleContrat}{0,0}"),
                ("Category", "@{procurementCategory-categorieApprovisionnement}"),
                ("Supplier", "@{supplierStandardizedName-nomNormaliseFournisseur-eng}")
            ]
        )
        p.add_tools(hover)
        
        p.legend.location = "top_left"
        p.legend.click_policy = "hide"
        
        return p
    
    def create_value_histogram(self, data):
        """Create histogram of contract values"""
        if data is None or len(data) == 0:
            return self.create_empty_chart("No value data available")
            
        values = data['totalContractValue-valeurTotaleContrat'].values
        values = values[values > 0]  # Remove zeros
        
        if len(values) == 0:
            return self.create_empty_chart("No positive values found")
            
        # Use NumPy for histogram calculation
        hist, edges = np.histogram(np.log10(values), bins=30)
        
        # Create data source
        hist_df = pd.DataFrame({
            'left': edges[:-1],
            'right': edges[1:],
            'top': hist,
            'bottom': [0] * len(hist)
        })
        source = ColumnDataSource(hist_df)
        
        p = figure(
            height=350,
            width=500,
            title="Contract Value Distribution (Log Scale)",
            tools="pan,wheel_zoom,reset,save",
            x_axis_label="Log10(Contract Value)",
            y_axis_label="Frequency"
        )
        
        p.quad(
            top='top',
            bottom='bottom',
            left='left',
            right='right',
            source=source,
            fill_color=self.colors['info'],
            line_color="white",
            alpha=0.8
        )
        
        # Add statistics lines
        mean_val = np.mean(np.log10(values))
        median_val = np.median(np.log10(values))
        
        p.line([mean_val, mean_val], [0, max(hist)], 
               line_color=self.colors['danger'], 
               line_width=2, 
               legend_label=f"Mean: 10^{mean_val:.1f}")
        p.line([median_val, median_val], [0, max(hist)], 
               line_color=self.colors['success'], 
               line_width=2, 
               legend_label=f"Median: 10^{median_val:.1f}")
        
        p.legend.location = "top_right"
        
        return p
    
    def create_supplier_size_chart(self, data):
        """Create supplier size distribution chart"""
        if data is None or len(data) == 0:
            return self.create_empty_chart("No supplier size data available")
            
        if 'supplier_size_category' not in data.columns:
            return self.create_empty_chart("Supplier size categories not available")
            
        size_data = data.groupby('supplier_size_category').size().reset_index(name='count')
        
        # Order categories
        size_order = ['Small (SME)', 'Medium', 'Large', 'Unknown']
        size_data['order'] = size_data['supplier_size_category'].map(
            {cat: i for i, cat in enumerate(size_order)}
        )
        size_data = size_data.sort_values('order')
        
        source = ColumnDataSource(size_data)
        
        p = figure(
            x_range=size_data['supplier_size_category'].tolist(),
            height=350,
            width=400,
            title="Supplier Size Distribution",
            toolbar_location=None
        )
        
        colors = [self.colors['success'], self.colors['warning'], 
                 self.colors['danger'], self.colors['info']]
        
        p.vbar(
            x='supplier_size_category',
            top='count',
            width=0.8,
            source=source,
            color=factor_cmap('supplier_size_category', 
                            palette=colors[:len(size_data)],
                            factors=size_data['supplier_size_category'].tolist())
        )
        
        p.xaxis.axis_label = "Company Size"
        p.yaxis.axis_label = "Number of Contracts"
        
        hover = HoverTool(
            tooltips=[
                ("Size Category", "@supplier_size_category"),
                ("Count", "@count")
            ]
        )
        p.add_tools(hover)
        
        return p
    
    def create_method_chart(self, data):
        """Create procurement method breakdown chart"""
        if data is None or len(data) == 0:
            return self.create_empty_chart("No procurement method data available")
            
        method_data = data.groupby('procurementMethod-methodeApprovisionnement-eng').agg({
            'totalContractValue-valeurTotaleContrat': ['count', 'sum']
        }).reset_index()
        method_data.columns = ['method', 'count', 'total_value']
        
        # Calculate percentages
        method_data['percentage'] = (method_data['count'] / method_data['count'].sum() * 100).round(1)
        
        # Pie chart
        method_data['angle'] = method_data['count'] / method_data['count'].sum() * 2 * pi
        method_data['color'] = Category20[20][:len(method_data)]
        
        source = ColumnDataSource(method_data)
        
        p = figure(
            height=350,
            width=400,
            title="Procurement Methods",
            toolbar_location=None,
            tools="hover",
            tooltips=[
                ("Method", "@method"),
                ("Contracts", "@count"),
                ("Percentage", "@percentage%"),
                ("Total Value", "$@total_value{0,0}")
            ],
            x_range=(-0.5, 1.0)
        )
        
        p.wedge(
            x=0, y=1,
            radius=0.35,
            start_angle=cumsum('angle', include_zero=True),
            end_angle=cumsum('angle'),
            line_color="white",
            fill_color='color',
            legend_field='method',
            source=source
        )
        
        p.axis.axis_label = None
        p.axis.visible = False
        p.grid.grid_line_color = None
        p.legend.label_text_font_size = "10px"
        
        return p
    
    def create_selection_criteria_chart(self, data):
        """Create selection criteria analysis chart"""
        if data is None or len(data) == 0:
            return self.create_empty_chart("No selection criteria data available")
            
        criteria_data = data['selectionCriteria-criteresSelection-eng'].value_counts().head(8)
        
        if len(criteria_data) == 0:
            return self.create_empty_chart("No selection criteria found")
            
        # Create DataFrame for source
        criteria_df = pd.DataFrame({
            'criteria': criteria_data.index.tolist(),
            'count': criteria_data.values
        })
        
        # Truncate long labels
        criteria_df['criteria_short'] = criteria_df['criteria'].apply(
            lambda x: x[:30] + '...' if len(str(x)) > 30 else str(x)
        )
        
        source = ColumnDataSource(criteria_df)
        
        p = figure(
            x_range=criteria_df['criteria_short'].tolist(),
            height=350,
            width=600,
            title="Selection Criteria Distribution",
            toolbar_location=None
        )
        
        p.vbar(
            x='criteria_short',
            top='count',
            width=0.8,
            source=source,
            color=self.colors['warning'],
            alpha=0.8
        )
        
        p.xaxis.major_label_orientation = pi/3
        p.yaxis.axis_label = "Number of Contracts"
        
        hover = HoverTool(
            tooltips=[
                ("Criteria", "@criteria"),
                ("Count", "@count")
            ]
        )
        p.add_tools(hover)
        
        return p
    
    def create_correlation_heatmap(self, data):
        """Create correlation heatmap using NumPy"""
        if data is None or len(data) == 0:
            return self.create_empty_chart("No data for correlation analysis")
            
        # Select numeric columns
        numeric_cols = [
            'totalContractValue-valeurTotaleContrat',
            'duration_days',
            'month',
            'quarter',
            'value_percentile'
        ]
        
        # Filter existing columns
        valid_cols = [col for col in numeric_cols if col in data.columns]
        
        if len(valid_cols) < 2:
            return self.create_empty_chart("Insufficient numeric data for correlation")
            
        # Calculate correlation matrix using NumPy
        corr_data = data[valid_cols].dropna()
        
        if len(corr_data) == 0:
            return self.create_empty_chart("No valid data for correlation")
            
        # NumPy correlation calculation
        corr_matrix = np.corrcoef(corr_data.values.T)
        
        # Prepare data for heatmap
        corr_df = pd.DataFrame(corr_matrix, index=valid_cols, columns=valid_cols)
        corr_df.index.name = 'var1'
        corr_df.columns.name = 'var2'
        
        # Reshape for Bokeh
        corr_df = corr_df.stack().rename("value").reset_index()
        
        source = ColumnDataSource(corr_df)
        
        # Create heatmap
        colors = RdYlBu11[::-1]  # Reverse for better color mapping
        mapper = LinearColorMapper(palette=colors, low=-1, high=1)
        
        p = figure(
            x_range=valid_cols,
            y_range=list(reversed(valid_cols)),
            height=400,
            width=500,
            title="Feature Correlation Heatmap",
            toolbar_location=None,
            tools=""
        )
        
        p.rect(
            x="var1",
            y="var2",
            width=1,
            height=1,
            source=source,
            fill_color={'field': 'value', 'transform': mapper},
            line_color=None
        )
        
        color_bar = ColorBar(
            color_mapper=mapper,
            width=8,
            location=(0, 0),
            title="Correlation"
        )
        
        p.add_layout(color_bar, 'right')
        p.xaxis.major_label_orientation = pi/4
        
        hover = HoverTool(
            tooltips=[
                ("Variables", "@var1 vs @var2"),
                ("Correlation", "@value{0.00}")
            ]
        )
        p.add_tools(hover)
        
        return p
    
    def create_empty_chart(self, message="No data available"):
        """Create an empty chart with a message"""
        p = figure(
            height=350,
            width=500,
            title=message,
            toolbar_location=None
        )
        p.text(
            x=[0.5],
            y=[0.5],
            text=[message],
            text_align="center",
            text_baseline="middle",
            text_font_size="14pt",
            text_color="gray"
        )
        p.xaxis.visible = False
        p.yaxis.visible = False
        p.grid.visible = False
        return p