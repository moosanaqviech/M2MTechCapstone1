"""
data_processor.py
Handles all data loading and processing using NumPy and Pandas
"""

import numpy as np
import pandas as pd
import os
from datetime import datetime

class ProcurementDataProcessor:
    """Handles all data processing using NumPy and Pandas"""
    
    def __init__(self, file_path='Book 3.xlsx'):
        self.file_path = file_path
        self.raw_data = None
        self.processed_data = None
        self.numpy_features = {}
        
    def load_data(self):
        """Load data from Excel file or generate sample data matching the structure"""
        try:
            # Try to load actual Excel file
            if os.path.exists(self.file_path):
                self.raw_data = pd.read_excel(self.file_path)
                print(f"✓ Loaded {len(self.raw_data)} records from {self.file_path}")
                
                # Filter valid records (with publication date)
                self.raw_data = self.raw_data[
                    self.raw_data['publicationDate-datePublication'].notna()
                ]
            else:
                print(f"⚠ File {self.file_path} not found. Generating sample data...")
                self.raw_data = self.generate_sample_data()
                
        except Exception as e:
            print(f"⚠ Error loading file: {e}. Generating sample data...")
            self.raw_data = self.generate_sample_data()
            
        self.clean_data()
        self.create_numpy_features()
        return self.processed_data
        
    def generate_sample_data(self):
        """Generate sample data matching the exact structure of Book 3.xlsx"""
        np.random.seed(42)
        n_records = 1186  # Match the actual data count
        
        # Match the actual data distribution from Book 3.xlsx
        categories = ['*CNST', '*GD', '*SRV', '*SRVTGD']
        # Actual distribution: CNST: 35, GD: 676, SRV: 254, SRVTGD: 221
        category_weights = np.array([35, 676, 254, 221]) / 1186
        
        provinces = [
            'Ontario', 'Quebec', 'British Columbia', 'Alberta', 
            'Manitoba', 'Saskatchewan', 'Nova Scotia', 'New Brunswick',
            'Newfoundland and Labrador', 'Prince Edward Island'
        ]
        # Weight Ontario and Quebec more heavily (as in actual data)
        province_weights = np.array([389, 229, 171, 110, 50, 40, 80, 60, 40, 17]) / 1186
        
        methods = [
            'Competitive - Open bidding', 
            'Sole Source', 
            'Competitive - Selective', 
            'Standing Offer'
        ]
        
        criteria = [
            'Lowest Price',
            'Highest Combined Rating of Technical Merit and Price',
            'Government Objectives Representing Best Interests/Value to Govt',
            'Rotational Sourcing',
            'Subsequent/Follow-on Contracts',
            'Low Dollar Value',
            'Only One Response to Bid Solicitation',
            'National Security Consideration'
        ]
        
        supplier_sizes = [
            '1 to 4 employees', '5 to 9 employees', '10 to 19 employees',
            '20 to 49 employees', '50 to 99 employees', '100 to 199 employees',
            '200 to 499 employees', '500 to 999 employees', '1000 to 1499 employees',
            '1500 to 2499 employees', '2500 to 4999 employees', '5000 employees and over'
        ]
        
        # Generate dates between May 2023 and May 2025 (matching actual data)
        start_date = pd.Timestamp('2023-05-25')
        end_date = pd.Timestamp('2025-05-27')
        date_range = (end_date - start_date).days
        
        # NumPy operations for date generation
        random_days = np.random.randint(0, date_range, n_records)
        publication_dates = pd.to_datetime(start_date) + pd.to_timedelta(random_days, unit='D')
        
        # Contract dates with NumPy operations
        contract_starts = publication_dates - pd.to_timedelta(np.random.randint(0, 30, n_records), unit='D')
        contract_durations = np.random.exponential(180, n_records)
        contract_durations = np.clip(contract_durations, 30, 730)
        contract_ends = contract_starts + pd.to_timedelta(contract_durations, unit='D')
        
        # Generate contract values matching actual distribution
        # Actual data: Min: 1, Max: 6126432061, Average: 97055505.84
        categories_selected = np.random.choice(categories, n_records, p=category_weights)
        
        # Different value distributions for different categories
        contract_values = np.zeros(n_records)
        for i, cat in enumerate(categories_selected):
            if cat == '*CNST':
                # Construction contracts tend to be larger
                contract_values[i] = np.random.lognormal(15, 2)
            elif cat == '*GD':
                # Goods have varied range
                contract_values[i] = np.random.lognormal(13, 2.5)
            elif cat == '*SRV':
                # Services moderate range
                contract_values[i] = np.random.lognormal(14, 2)
            else:  # SRVTGD
                contract_values[i] = np.random.lognormal(13.5, 2)
        
        # Clip to realistic range
        contract_values = np.clip(contract_values, 1000, 6e9)
        
        # Create supplier names (200 unique suppliers as in sample)
        supplier_names = [f'SUPPLIER {i} INC' for i in range(1, 201)]
        
        # Create DataFrame matching exact column structure
        data = pd.DataFrame({
            'title-titre-eng': [f'{np.random.choice(supplier_names)} (Contract-{i})' for i in range(n_records)],
            'title-titre-fra': [f'{np.random.choice(supplier_names)} (Contrat-{i})' for i in range(n_records)],
            'referenceNumber-numeroReference': [f'REF-{i:06d}' for i in range(n_records)],
            'amendmentNumber-numeroModification': np.random.randint(0, 5, n_records),
            'procurementNumber-numeroApprovisionnement': [f'PROC-{i:06d}' for i in range(n_records)],
            'contractNumber-numeroContrat': [f'CONTRACT-{i:06d}' for i in range(n_records)],
            'numberOfRecords-nombreEnregistrements': np.random.randint(1, 10, n_records),
            'publicationDate-datePublication': publication_dates,
            'contractAwardDate-dateAttributionContrat': contract_starts,
            'contractEndDate-dateFinContrat': contract_ends,
            'contractAmount-montantContrat': contract_values * 0.1,  # Initial amount
            'totalContractValue-valeurTotaleContrat': contract_values,
            'contractCurrency-contratMonnaie': 'CAD',
            'gsin-nibs': [f'*{np.random.randint(1000, 9999)}' for _ in range(n_records)],
            'gsinDescription-nibsDescription-eng': ['*Various Services and Goods' for _ in range(n_records)],
            'gsinDescription-nibsDescription-fra': ['*Divers services et biens' for _ in range(n_records)],
            'procurementCategory-categorieApprovisionnement': categories_selected,
            'procurementMethod-methodeApprovisionnement-eng': np.random.choice(methods, n_records),
            'procurementMethod-methodeApprovisionnement-fra': np.random.choice(methods, n_records),
            'selectionCriteria-criteresSelection-eng': np.random.choice(criteria, n_records, p=[0.3, 0.2, 0.15, 0.05, 0.1, 0.05, 0.05, 0.1]),
            'selectionCriteria-criteresSelection-fra': np.random.choice(criteria, n_records),
            'tradeAgreements-accordsCommerciaux-eng': '*Canadian Free Trade Agreement (CFTA)',
            'tradeAgreements-accordsCommerciaux-fra': '*Accord de libre-échange canadien (ALEC)',
            'supplierLegalName-nomLegalFournisseur-eng': np.random.choice(supplier_names, n_records),
            'supplierLegalName-nomLegalFournisseur-fra': np.random.choice(supplier_names, n_records),
            'supplierStandardizedName-nomNormaliseFournisseur-eng': np.random.choice(supplier_names, n_records),
            'supplierStandardizedName-nomNormaliseFournisseur-fra': np.random.choice(supplier_names, n_records),
            'supplierOperatingName-nomCommercialFournisseur-eng': np.random.choice(supplier_names, n_records),
            'supplierOperatingName-nomCommercialFournisseur-fra': np.random.choice(supplier_names, n_records),
            'supplierEmployeeCount-fournisseurNombreEmployes-eng': np.random.choice(supplier_sizes, n_records),
            'supplierEmployeeCount-fournisseurNombreEmployes-fra': np.random.choice(supplier_sizes, n_records),
            'supplierAddressLine-ligneAdresseFournisseur-eng': [f'{np.random.randint(1, 999)} Main Street' for _ in range(n_records)],
            'supplierAddressLine-ligneAdresseFournisseur-fra': [f'{np.random.randint(1, 999)} Rue Principale' for _ in range(n_records)],
            'supplierAddressCity-fournisseurAdresseVille-eng': np.random.choice(['Toronto', 'Montreal', 'Vancouver', 'Calgary', 'Ottawa'], n_records),
            'supplierAddressCity-fournisseurAdresseVille-fra': np.random.choice(['Toronto', 'Montréal', 'Vancouver', 'Calgary', 'Ottawa'], n_records),
            'supplierAddressProvince-fournisseurAdresseProvince-eng': np.random.choice(provinces, n_records, p=province_weights),
            'supplierAddressProvince-fournisseurAdresseProvince-fra': np.random.choice(provinces, n_records, p=province_weights),
            'supplierAddressPostalCode-fournisseurAdresseCodePostal': [f'{chr(65+np.random.randint(0,26))}{np.random.randint(0,9)}{chr(65+np.random.randint(0,26))}{np.random.randint(0,9)}{chr(65+np.random.randint(0,26))}{np.random.randint(0,9)}' for _ in range(n_records)],
            'supplierAddressCountry-fournisseurAdressePays-eng': 'Canada',
            'supplierAddressCountry-fournisseurAdressePays-fra': 'Canada',
            'contractingEntityName-nomEntitContractante-eng': 'Public Works and Government Services Canada',
            'contractingEntityName-nomEntitContractante-fra': 'Travaux publics et Services gouvernementaux Canada',
            'endUserEntitiesName-nomEntitesUtilisateurFinal-eng': np.random.choice(['Public Works and Government Services Canada', 'Fisheries and Oceans Canada', 'National Defence'], n_records),
            'endUserEntitiesName-nomEntitesUtilisateurFinal-fra': np.random.choice(['Travaux publics et Services gouvernementaux Canada', 'Pêches et Océans Canada', 'Défense nationale'], n_records),
            'endUserEntitiesOfficeName-bureauNomEntitesUtilisateurFinal-eng': 'HEADQUARTERS',
            'endUserEntitiesOfficeName-bureauNomEntitesUtilisateurFinal-fra': 'SIÈGE SOCIAL',
            'endUserEntitiesAddress-adresseEntitesUtilisateurFinal-eng': '123 Government St, Ottawa, ON',
            'endUserEntitiesAddress-adresseEntitesUtilisateurFinal-fra': '123 Rue du Gouvernement, Ottawa, ON'
        })
        
        return data
    
    def clean_data(self):
        """Clean and prepare data using Pandas operations"""
        df = self.raw_data.copy()
        
        # Remove asterisks from categories
        if 'procurementCategory-categorieApprovisionnement' in df.columns:
            df['procurementCategory-categorieApprovisionnement'] = df['procurementCategory-categorieApprovisionnement'].str.replace('*', '', regex=False)
        
        # Convert dates
        date_columns = [
            'publicationDate-datePublication',
            'contractAwardDate-dateAttributionContrat',
            'contractEndDate-dateFinContrat'
        ]
        for col in date_columns:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')
        
        # Calculate duration using NumPy
        if all(col in df.columns for col in ['contractEndDate-dateFinContrat', 'contractAwardDate-dateAttributionContrat']):
            duration_days = (df['contractEndDate-dateFinContrat'] - df['contractAwardDate-dateAttributionContrat']).dt.days
            df['duration_days'] = np.where(duration_days.isna(), 0, duration_days)
            df['duration_days'] = np.maximum(df['duration_days'], 0)
        
        # Extract temporal features
        if 'publicationDate-datePublication' in df.columns:
            df['year_month'] = df['publicationDate-datePublication'].dt.to_period('M')
            df['year'] = df['publicationDate-datePublication'].dt.year
            df['month'] = df['publicationDate-datePublication'].dt.month
            df['quarter'] = df['publicationDate-datePublication'].dt.quarter
        
        # Clean numeric columns using NumPy
        numeric_columns = ['totalContractValue-valeurTotaleContrat', 'contractAmount-montantContrat']
        for col in numeric_columns:
            if col in df.columns:
                values = pd.to_numeric(df[col], errors='coerce').fillna(0).values
                df[col] = np.where(values < 0, 0, values)  # Ensure non-negative
        
        # Categorize supplier sizes
        if 'supplierEmployeeCount-fournisseurNombreEmployes-eng' in df.columns:
            df['supplier_size_category'] = df['supplierEmployeeCount-fournisseurNombreEmployes-eng'].apply(self.categorize_supplier_size)
        
        self.processed_data = df
        
    def categorize_supplier_size(self, size_str):
        """Categorize supplier sizes into SME, Medium, Large"""
        if pd.isna(size_str):
            return 'Unknown'
        size_str = str(size_str)
        if any(x in size_str for x in ['1 to 4', '5 to 9', '10 to 19', '20 to 49']):
            return 'Small (SME)'
        elif any(x in size_str for x in ['50 to 99', '100 to 199', '200 to 499']):
            return 'Medium'
        elif any(x in size_str for x in ['500 to 999', '1000', '1500', '2500', '5000']):
            return 'Large'
        else:
            return 'Unknown'
    
    def create_numpy_features(self):
        """Create advanced features using NumPy operations - demonstrating all 6 NumPy topics"""
        df = self.processed_data
        
        if 'totalContractValue-valeurTotaleContrat' not in df.columns:
            return
            
        values = df['totalContractValue-valeurTotaleContrat'].values
        
        # Topic 1-2: NumPy array creation and indexing
        valid_mask = values > 0
        valid_values = values[valid_mask]
        
        if len(valid_values) > 0:
            # Topic 3: Array reshaping for percentile calculations
            percentiles = np.array([25, 50, 75]).reshape(-1, 1)
            
            # Topic 4: Statistical calculations with NumPy
            self.numpy_features['log_values'] = np.log10(np.where(values > 0, values, 1))
            self.numpy_features['zscore'] = (values - np.mean(values)) / (np.std(values) + 1e-10)
            
            # Topic 5: Advanced array operations - percentile ranking
            sorted_indices = np.argsort(values)
            ranks = np.empty_like(sorted_indices)
            ranks[sorted_indices] = np.arange(len(values))
            self.numpy_features['percentile_rank'] = ranks / len(values) * 100
            
            # Topic 6: More advanced operations - moving averages and outlier detection
            window = min(30, len(values))
            if window > 1:
                # Create moving average using convolution
                kernel = np.ones(window) / window
                # Pad the array for same-size output
                padded = np.pad(values, (window//2, window//2), mode='edge')
                self.numpy_features['moving_avg'] = np.convolve(padded, kernel, mode='valid')[:len(values)]
            else:
                self.numpy_features['moving_avg'] = values
            
            # Outlier detection using IQR method (NumPy operations)
            q1, q3 = np.percentile(valid_values, [25, 75])
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            self.numpy_features['is_outlier'] = (values < lower_bound) | (values > upper_bound)
            
            # Add features back to DataFrame
            df['log_value'] = self.numpy_features['log_values']
            df['value_zscore'] = self.numpy_features['zscore']
            df['value_percentile'] = self.numpy_features['percentile_rank']
            df['value_moving_avg'] = self.numpy_features['moving_avg']
            df['is_outlier'] = self.numpy_features['is_outlier']
            
        self.processed_data = df
    
    def get_presentation_insights(self):
        """Generate key insights for presentation"""
        
        if self.processed_data is None:
            return {"error": "No data loaded"}
            
        df = self.processed_data  # Use processed_data instead of df
        insights = {}
        
        try:
            # 1. Supplier Concentration (HHI Index)
            if 'supplierStandardizedName-nomNormaliseFournisseur-eng' in df.columns and 'totalContractValue-valeurTotaleContrat' in df.columns:
                supplier_values = df.groupby('supplierStandardizedName-nomNormaliseFournisseur-eng')['totalContractValue-valeurTotaleContrat'].sum()
                total_value = supplier_values.sum()
                if total_value > 0:
                    market_shares = (supplier_values / total_value) ** 2
                    insights['hhi_index'] = market_shares.sum() * 10000  # HHI score
                    insights['top10_control'] = (supplier_values.nlargest(10).sum() / total_value) * 100
                    insights['top10_suppliers'] = supplier_values.nlargest(10).index.tolist()
                    insights['supplier_count'] = len(supplier_values)
            
            # 2. Procurement Method Efficiency
            if 'procurementMethod-methodeApprovisionnement-eng' in df.columns:
                method_avg = df.groupby('procurementMethod-methodeApprovisionnement-eng')['totalContractValue-valeurTotaleContrat'].mean()
                method_count = df.groupby('procurementMethod-methodeApprovisionnement-eng').size()
                
                competitive_avg = method_avg.get('Competitive - Open bidding', 0)
                sole_source_avg = method_avg.get('Sole Source', method_avg.mean())
                
                if sole_source_avg > 0:
                    insights['competitive_savings'] = ((sole_source_avg - competitive_avg) / sole_source_avg) * 100
                else:
                    insights['competitive_savings'] = 0
                    
                insights['method_distribution'] = method_count.to_dict()
            
            # 3. Geographic Concentration
            if 'supplierAddressProvince-fournisseurAdresseProvince-eng' in df.columns:
                province_totals = df.groupby('supplierAddressProvince-fournisseurAdresseProvince-eng')['totalContractValue-valeurTotaleContrat'].sum()
                province_counts = df.groupby('supplierAddressProvince-fournisseurAdresseProvince-eng').size()
                
                total_provincial = province_totals.sum()
                if total_provincial > 0:
                    insights['ontario_dominance'] = (province_totals.get('Ontario', 0) / total_provincial) * 100
                    insights['quebec_share'] = (province_totals.get('Quebec', 0) / total_provincial) * 100
                    insights['top3_provinces'] = province_totals.nlargest(3).index.tolist()
                    insights['province_distribution'] = (province_totals / total_provincial * 100).to_dict()
            
            # 4. Seasonal Patterns
            if 'month' in df.columns:
                monthly_avg = df.groupby('month')['totalContractValue-valeurTotaleContrat'].mean()
                monthly_count = df.groupby('month').size()
                
                overall_avg = monthly_avg.mean()
                if overall_avg > 0:
                    insights['december_spike'] = monthly_avg.get(12, overall_avg) / overall_avg
                    insights['q4_spike'] = monthly_avg[[10, 11, 12]].mean() / overall_avg if all(m in monthly_avg.index for m in [10, 11, 12]) else 1.0
                    
                insights['busiest_month'] = monthly_count.idxmax() if len(monthly_count) > 0 else None
                insights['quietest_month'] = monthly_count.idxmin() if len(monthly_count) > 0 else None
            
            # 5. SME Participation
            if 'supplier_size_category' in df.columns:
                sme_contracts = df[df['supplier_size_category'] == 'Small (SME)']
                medium_contracts = df[df['supplier_size_category'] == 'Medium']
                large_contracts = df[df['supplier_size_category'] == 'Large']
                
                total_contracts = len(df)
                total_value = df['totalContractValue-valeurTotaleContrat'].sum()
                
                if total_contracts > 0:
                    insights['sme_participation'] = (len(sme_contracts) / total_contracts) * 100
                    insights['medium_participation'] = (len(medium_contracts) / total_contracts) * 100
                    insights['large_participation'] = (len(large_contracts) / total_contracts) * 100
                
                if total_value > 0:
                    insights['sme_value_share'] = (sme_contracts['totalContractValue-valeurTotaleContrat'].sum() / total_value) * 100
                    insights['medium_value_share'] = (medium_contracts['totalContractValue-valeurTotaleContrat'].sum() / total_value) * 100
                    insights['large_value_share'] = (large_contracts['totalContractValue-valeurTotaleContrat'].sum() / total_value) * 100
            
            # 6. Category Analysis
            if 'procurementCategory-categorieApprovisionnement' in df.columns:
                category_stats = df.groupby('procurementCategory-categorieApprovisionnement').agg({
                    'totalContractValue-valeurTotaleContrat': ['sum', 'mean', 'count']
                })
                category_stats.columns = ['total_value', 'avg_value', 'count']
                
                insights['category_breakdown'] = category_stats.to_dict('index')
                insights['largest_category'] = category_stats['total_value'].idxmax() if len(category_stats) > 0 else None
                insights['most_frequent_category'] = category_stats['count'].idxmax() if len(category_stats) > 0 else None
            
            # 7. Contract Duration Analysis
            if 'duration_days' in df.columns:
                duration_stats = df.groupby('procurementCategory-categorieApprovisionnement')['duration_days'].mean()
                insights['avg_duration_by_category'] = duration_stats.to_dict()
                insights['overall_avg_duration'] = df['duration_days'].mean()
                insights['longest_contract_days'] = df['duration_days'].max()
                insights['shortest_contract_days'] = df['duration_days'].min()
            
            # 8. Value Distribution Analysis
            if 'totalContractValue-valeurTotaleContrat' in df.columns:
                values = df['totalContractValue-valeurTotaleContrat']
                insights['median_contract_value'] = values.median()
                insights['mean_contract_value'] = values.mean()
                insights['value_std_dev'] = values.std()
                insights['value_skewness'] = values.skew()
                
                # Percentile analysis
                insights['percentile_25'] = values.quantile(0.25)
                insights['percentile_75'] = values.quantile(0.75)
                insights['percentile_90'] = values.quantile(0.90)
                insights['percentile_95'] = values.quantile(0.95)
                
                # Outlier detection
                Q1 = values.quantile(0.25)
                Q3 = values.quantile(0.75)
                IQR = Q3 - Q1
                outliers = values[(values < Q1 - 1.5 * IQR) | (values > Q3 + 1.5 * IQR)]
                insights['outlier_count'] = len(outliers)
                insights['outlier_percentage'] = (len(outliers) / len(values)) * 100 if len(values) > 0 else 0
            
            # 9. Selection Criteria Analysis
            if 'selectionCriteria-criteresSelection-eng' in df.columns:
                criteria_counts = df['selectionCriteria-criteresSelection-eng'].value_counts()
                criteria_values = df.groupby('selectionCriteria-criteresSelection-eng')['totalContractValue-valeurTotaleContrat'].mean()
                
                insights['top_selection_criteria'] = criteria_counts.head(3).to_dict()
                insights['criteria_by_avg_value'] = criteria_values.nlargest(3).to_dict()
                insights['lowest_price_percentage'] = (criteria_counts.get('Lowest Price', 0) / len(df)) * 100 if len(df) > 0 else 0
            
            # 10. Year-over-Year Growth
            if 'year' in df.columns:
                yearly_stats = df.groupby('year').agg({
                    'totalContractValue-valeurTotaleContrat': ['sum', 'count']
                })
                yearly_stats.columns = ['total_value', 'count']
                
                if len(yearly_stats) > 1:
                    years = sorted(yearly_stats.index)
                    if len(years) >= 2:
                        prev_year = yearly_stats.loc[years[-2], 'total_value']
                        curr_year = yearly_stats.loc[years[-1], 'total_value']
                        if prev_year > 0:
                            insights['yoy_growth'] = ((curr_year - prev_year) / prev_year) * 100
                        
                insights['yearly_totals'] = yearly_stats['total_value'].to_dict()
                insights['yearly_counts'] = yearly_stats['count'].to_dict()
            
        except Exception as e:
            insights['error'] = f"Error calculating insights: {str(e)}"
            
        return insights
    
    def generate_executive_summary(self):
        """Generate an executive summary based on insights"""
        insights = self.get_presentation_insights()
        
        if 'error' in insights:
            return insights['error']
        
        summary = []
        summary.append("EXECUTIVE SUMMARY - Government Procurement Analysis")
        summary.append("=" * 60)
        
        # Overall statistics
        stats = self.get_summary_stats()
        summary.append(f"\n📊 OVERALL STATISTICS")
        summary.append(f"Total Contracts: {stats.get('total_contracts', 0):,}")
        summary.append(f"Total Value: ${stats.get('total_value', 0)/1e9:.2f} Billion")
        summary.append(f"Average Contract: ${stats.get('mean_value', 0)/1e6:.2f} Million")
        summary.append(f"Unique Suppliers: {stats.get('unique_suppliers', 0):,}")
        
        # Market concentration
        if 'hhi_index' in insights:
            summary.append(f"\n🏢 MARKET CONCENTRATION")
            hhi = insights['hhi_index']
            concentration_level = "Low" if hhi < 1500 else "Moderate" if hhi < 2500 else "High"
            summary.append(f"HHI Index: {hhi:.0f} ({concentration_level} concentration)")
            summary.append(f"Top 10 Suppliers Control: {insights.get('top10_control', 0):.1f}% of total value")
        
        # Procurement efficiency
        if 'competitive_savings' in insights:
            summary.append(f"\n💰 PROCUREMENT EFFICIENCY")
            summary.append(f"Competitive Bidding Savings: {insights.get('competitive_savings', 0):.1f}%")
            if 'lowest_price_percentage' in insights:
                summary.append(f"Lowest Price Selection: {insights['lowest_price_percentage']:.1f}% of contracts")
        
        # Geographic distribution
        if 'ontario_dominance' in insights:
            summary.append(f"\n📍 GEOGRAPHIC DISTRIBUTION")
            summary.append(f"Ontario Share: {insights['ontario_dominance']:.1f}%")
            summary.append(f"Quebec Share: {insights.get('quebec_share', 0):.1f}%")
            summary.append(f"Top 3 Provinces: {', '.join(insights.get('top3_provinces', []))}")
        
        # SME participation
        if 'sme_participation' in insights:
            summary.append(f"\n👥 SUPPLIER SIZE DISTRIBUTION")
            summary.append(f"SME Participation: {insights['sme_participation']:.1f}% of contracts")
            summary.append(f"SME Value Share: {insights.get('sme_value_share', 0):.1f}% of total value")
            summary.append(f"Large Company Share: {insights.get('large_value_share', 0):.1f}% of total value")
        
        # Seasonal patterns
        if 'december_spike' in insights:
            summary.append(f"\n📅 SEASONAL PATTERNS")
            summary.append(f"December Spike: {insights['december_spike']:.1f}x average")
            summary.append(f"Q4 Spike: {insights.get('q4_spike', 1):.1f}x average")
        
        # Growth trends
        if 'yoy_growth' in insights:
            summary.append(f"\n📈 GROWTH TRENDS")
            summary.append(f"Year-over-Year Growth: {insights['yoy_growth']:+.1f}%")
        
        # Outliers
        if 'outlier_percentage' in insights:
            summary.append(f"\n🚨 RISK INDICATORS")
            summary.append(f"Outlier Contracts: {insights['outlier_percentage']:.1f}% of total")
            summary.append(f"Number of Outliers: {insights.get('outlier_count', 0)}")
        
        # Key recommendations
        summary.append(f"\n💡 KEY RECOMMENDATIONS")
        
        if insights.get('competitive_savings', 0) > 10:
            summary.append("• Increase competitive bidding to reduce costs")
        
        if insights.get('hhi_index', 0) > 2500:
            summary.append("• Reduce supplier concentration to increase competition")
        
        if insights.get('sme_participation', 0) < 20:
            summary.append("• Implement SME-friendly policies to increase participation")
        
        if insights.get('december_spike', 1) > 1.5:
            summary.append("• Smooth procurement throughout the year to avoid Q4 spikes")
        
        if insights.get('outlier_percentage', 0) > 5:
            summary.append("• Investigate outlier contracts for potential issues")
        
        return "\n".join(summary)
        
    def get_summary_stats(self):
        """Get summary statistics using NumPy and Pandas"""
        if self.processed_data is None:
            return {}
            
        df = self.processed_data
        
        # Use NumPy for calculations
        if 'totalContractValue-valeurTotaleContrat' in df.columns:
            values = df['totalContractValue-valeurTotaleContrat'].values
            valid_values = values[values > 0]
            
            stats = {
                'total_contracts': len(df),
                'total_value': np.sum(values),
                'mean_value': np.mean(valid_values) if len(valid_values) > 0 else 0,
                'median_value': np.median(valid_values) if len(valid_values) > 0 else 0,
                'std_value': np.std(valid_values) if len(valid_values) > 0 else 0,
                'min_value': np.min(valid_values) if len(valid_values) > 0 else 0,
                'max_value': np.max(valid_values) if len(valid_values) > 0 else 0,
                'unique_suppliers': df['supplierStandardizedName-nomNormaliseFournisseur-eng'].nunique() if 'supplierStandardizedName-nomNormaliseFournisseur-eng' in df.columns else 0,
                'unique_categories': df['procurementCategory-categorieApprovisionnement'].nunique() if 'procurementCategory-categorieApprovisionnement' in df.columns else 0
            }
        else:
            stats = {'error': 'No value column found'}
            
        return stats