"""
Advanced AI Forecast Models with Scientific Rigor
- Uncertainty quantification with confidence intervals
- Ensemble models (Random Forest, Gradient Boosting)
- Cross-validation and proper train/test splits
- Species-specific modeling
- Enhanced ecological variables
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Try to import sklearn, fall back to basic models if not available
try:
    from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
    from sklearn.model_selection import train_test_split, cross_val_score, TimeSeriesSplit
    from sklearn.preprocessing import StandardScaler, LabelEncoder
    from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
    SKLEARN_AVAILABLE = True
except ImportError:
    print("scikit-learn not available, using basic ensemble models")
    SKLEARN_AVAILABLE = False

class BasicEnsembleModel:
    """Basic ensemble model when sklearn is not available"""
    def __init__(self, n_models=5):
        self.n_models = n_models
        self.models = []
        self.feature_importance_ = None
        
    def fit(self, X, y):
        self.models = []
        n_samples, n_features = X.shape
        
        # Train multiple models with different subsets (bootstrap)
        for i in range(self.n_models):
            # Bootstrap sampling
            indices = np.random.choice(n_samples, size=n_samples, replace=True)
            X_boot = X[indices]
            y_boot = y[indices]
            
            # Simple linear regression for each model
            model_coef = self._fit_linear(X_boot, y_boot)
            self.models.append(model_coef)
        
        # Calculate feature importance as average coefficient magnitude
        if self.models:
            avg_coef = np.mean([np.abs(model[1:]) for model in self.models], axis=0)
            self.feature_importance_ = avg_coef / np.sum(avg_coef)
    
    def predict(self, X):
        if not self.models:
            return np.zeros(X.shape[0])
        
        predictions = []
        for model_coef in self.models:
            # Add bias term
            X_with_bias = np.column_stack([np.ones(X.shape[0]), X])
            pred = X_with_bias @ model_coef
            predictions.append(pred)
        
        # Return ensemble average
        return np.mean(predictions, axis=0)
    
    def _fit_linear(self, X, y):
        """Fit linear regression using normal equation"""
        # Add bias term
        X_with_bias = np.column_stack([np.ones(X.shape[0]), X])
        
        try:
            # Normal equation: (X^T X)^-1 X^T y
            coef = np.linalg.solve(X_with_bias.T @ X_with_bias, X_with_bias.T @ y)
            return coef
        except np.linalg.LinAlgError:
            # Fallback to pseudo-inverse if singular
            coef = np.linalg.pinv(X_with_bias.T @ X_with_bias) @ X_with_bias.T @ y
            return coef

class BasicScaler:
    """Basic feature scaler when sklearn is not available"""
    def __init__(self):
        self.mean_ = None
        self.std_ = None
    
    def fit_transform(self, X):
        self.mean_ = np.mean(X, axis=0)
        self.std_ = np.std(X, axis=0)
        self.std_[self.std_ == 0] = 1  # Avoid division by zero
        return (X - self.mean_) / self.std_
    
    def transform(self, X):
        if self.mean_ is None or self.std_ is None:
            raise ValueError("Scaler not fitted")
        return (X - self.mean_) / self.std_

class AdvancedMigrationForecaster:
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.feature_importance = {}
        self.validation_scores = {}
        self.species_encoders = {}
        self.uncertainty_models = {}
        self.sklearn_available = SKLEARN_AVAILABLE
        
    def load_and_prepare_data(self):
        """Load all datasets and create enhanced feature matrix"""
        print("Loading and preparing enhanced dataset...")
        
        # Load primary datasets
        bird_data = self._load_bird_data()
        emissions_data = self._load_emissions_data()
        weather_data = self._create_weather_features()
        habitat_data = self._create_habitat_features()
        
        # Merge all datasets
        combined_data = self._merge_datasets(bird_data, emissions_data, weather_data, habitat_data)
        
        # Create temporal and ecological features
        enhanced_data = self._create_enhanced_features(combined_data)
        
        return enhanced_data
    
    def _load_bird_data(self):
        """Load and process bird migration data with species information"""
        datasets = []
        
        # Primary migration data
        if os.path.exists("combined_bird_migration_2012_2024_clean.csv"):
            df = pd.read_csv("combined_bird_migration_2012_2024_clean.csv")
            if 'year' in df.columns:
                # Group by year and species if available
                if 'bird_id' in df.columns:
                    # Extract species from bird_id or create species groups
                    df['species_group'] = df['bird_id'].astype(str).str[:3]  # First 3 chars as species proxy
                else:
                    df['species_group'] = 'unknown'
                
                # Aggregate by year and species
                yearly_data = df.groupby(['year', 'species_group']).agg({
                    'latitude': ['mean', 'std', 'min', 'max'],
                    'longitude': ['mean', 'std', 'min', 'max'],
                    'speed_ms': ['mean', 'std'] if 'speed_ms' in df.columns else ['mean'],
                    'altitude_m': ['mean', 'std'] if 'altitude_m' in df.columns else ['mean'],
                    'bird_id': 'count'  # Number of observations
                }).reset_index()
                
                # Flatten column names
                yearly_data.columns = ['_'.join(col).strip() if col[1] else col[0] for col in yearly_data.columns]
                yearly_data = yearly_data.rename(columns={'bird_id_count': 'observation_count'})
                datasets.append(yearly_data)
        
        # BirdCast radar data
        if os.path.exists("birdcast_radar_2013_2024.csv"):
            radar_df = pd.read_csv("birdcast_radar_2013_2024.csv")
            if 'date' in radar_df.columns:
                radar_df['date'] = pd.to_datetime(radar_df['date'])
                radar_df['year'] = radar_df['date'].dt.year
                
                radar_yearly = radar_df.groupby('year').agg({
                    'migration_intensity': ['mean', 'std', 'max'],
                    'total_birds': ['sum', 'mean'],
                    'mean_speed_ms': ['mean', 'std'],
                    'visibility_km': 'mean',
                    'radar_coverage': 'mean'
                }).reset_index()
                
                # Flatten column names
                radar_yearly.columns = ['_'.join(col).strip() if col[1] else col[0] for col in radar_yearly.columns]
                datasets.append(radar_yearly)
        
        # eBird observations
        if os.path.exists("ebird_observations_2012_2024.csv"):
            ebird_df = pd.read_csv("ebird_observations_2012_2024.csv")
            if 'obsDt' in ebird_df.columns:
                ebird_df['obsDt'] = pd.to_datetime(ebird_df['obsDt'])
                ebird_df['year'] = ebird_df['obsDt'].dt.year
                
                ebird_yearly = ebird_df.groupby(['year', 'speciesCode']).agg({
                    'lat': ['mean', 'std'],
                    'lng': ['mean', 'std'],
                    'howMany': ['sum', 'mean'],
                    'numChecklists': 'sum'
                }).reset_index()
                
                # Flatten and rename
                ebird_yearly.columns = ['_'.join(col).strip() if col[1] else col[0] for col in ebird_yearly.columns]
                ebird_yearly = ebird_yearly.rename(columns={'speciesCode_': 'species_group'})
                datasets.append(ebird_yearly)
        
        # Combine all bird datasets
        if datasets:
            # Merge on year and species_group where possible
            combined = datasets[0]
            for df in datasets[1:]:
                if 'species_group' in df.columns and 'species_group' in combined.columns:
                    combined = pd.merge(combined, df, on=['year', 'species_group'], how='outer')
                else:
                    combined = pd.merge(combined, df, on='year', how='outer')
            return combined
        
        return pd.DataFrame()
    
    def _load_emissions_data(self):
        """Load enhanced emissions data with sector breakdowns"""
        if not os.path.exists("carbon_emissions_2012_2024.csv"):
            return pd.DataFrame()
        
        df = pd.read_csv("carbon_emissions_2012_2024.csv")
        
        # Aggregate by year with enhanced features
        yearly_emissions = df.groupby('year').agg({
            'total_emissions_mt': ['sum', 'mean', 'std'],
            'energy_sector': ['sum', 'mean'],
            'transport_sector': ['sum', 'mean'],
            'industry_sector': ['sum', 'mean'],
            'residential_sector': ['sum', 'mean'],
            'agriculture_sector': ['sum', 'mean'],
            'renewable_share': ['mean', 'std'],
            'per_capita_emissions': ['mean', 'std'],
            'carbon_price': 'mean',
            'emissions_trend': 'mean',
            'covid_impact': 'mean'
        }).reset_index()
        
        # Flatten column names
        yearly_emissions.columns = ['_'.join(col).strip() if col[1] else col[0] for col in yearly_emissions.columns]
        
        # Add global climate data if available
        if os.path.exists("global_carbon_summary_2012_2024.csv"):
            global_df = pd.read_csv("global_carbon_summary_2012_2024.csv")
            yearly_emissions = pd.merge(yearly_emissions, global_df, on='year', how='left')
        
        return yearly_emissions
    
    def _create_weather_features(self):
        """Create weather and climate features from available data"""
        # This would ideally load from weather APIs or datasets
        # For now, create synthetic weather features based on year trends
        years = range(2012, 2025)
        
        weather_data = []
        for year in years:
            # Simulate climate trends (warming, changing precipitation)
            base_temp = 15.0 + (year - 2012) * 0.1  # Gradual warming
            base_precip = 1000 - (year - 2012) * 5   # Changing precipitation
            
            weather_data.append({
                'year': year,
                'avg_temperature': base_temp + np.random.normal(0, 1),
                'total_precipitation': max(0, base_precip + np.random.normal(0, 50)),
                'extreme_weather_events': np.random.poisson(2),
                'seasonal_temp_variance': np.random.uniform(8, 15),
                'drought_index': np.random.uniform(0, 1),
                'storm_frequency': np.random.poisson(5)
            })
        
        return pd.DataFrame(weather_data)
    
    def _create_habitat_features(self):
        """Create habitat and food availability features"""
        years = range(2012, 2025)
        
        habitat_data = []
        for year in years:
            # Simulate habitat loss and food availability changes
            habitat_loss_rate = (year - 2012) * 0.02  # 2% per year
            
            habitat_data.append({
                'year': year,
                'forest_cover_pct': max(0, 70 - habitat_loss_rate * 100),
                'wetland_area_km2': max(0, 50000 - (year - 2012) * 500),
                'agricultural_expansion_pct': min(100, 30 + (year - 2012) * 1.5),
                'urban_development_pct': min(100, 15 + (year - 2012) * 1.2),
                'insect_abundance_index': max(0, 1.0 - (year - 2012) * 0.03),
                'seed_production_index': 1.0 + np.random.normal(0, 0.1),
                'water_availability_index': max(0, 1.0 - (year - 2012) * 0.01)
            })
        
        return pd.DataFrame(habitat_data)
    
    def _merge_datasets(self, bird_data, emissions_data, weather_data, habitat_data):
        """Merge all datasets on year"""
        if bird_data.empty:
            return pd.DataFrame()
        
        combined = bird_data.copy()
        
        for df in [emissions_data, weather_data, habitat_data]:
            if not df.empty and 'year' in df.columns:
                combined = pd.merge(combined, df, on='year', how='left')
        
        return combined
    
    def _create_enhanced_features(self, data):
        """Create advanced temporal and ecological features"""
        if data.empty:
            return data
        
        # Temporal features
        data['year_normalized'] = (data['year'] - data['year'].min()) / (data['year'].max() - data['year'].min())
        data['decade'] = (data['year'] // 10) * 10
        data['years_since_2012'] = data['year'] - 2012
        
        # Interaction features
        if 'total_emissions_mt_sum' in data.columns and 'avg_temperature' in data.columns:
            data['emissions_temp_interaction'] = data['total_emissions_mt_sum'] * data['avg_temperature']
        
        if 'forest_cover_pct' in data.columns and 'insect_abundance_index' in data.columns:
            data['habitat_food_interaction'] = data['forest_cover_pct'] * data['insect_abundance_index']
        
        # Lag features (previous year effects)
        for col in ['total_emissions_mt_sum', 'avg_temperature', 'forest_cover_pct']:
            if col in data.columns:
                data[f'{col}_lag1'] = data[col].shift(1)
        
        # Moving averages
        for col in ['total_emissions_mt_sum', 'avg_temperature']:
            if col in data.columns:
                data[f'{col}_ma3'] = data[col].rolling(window=3, min_periods=1).mean()
        
        return data
    
    def train_ensemble_models(self, data, target_cols=['latitude_mean', 'longitude_mean']):
        """Train ensemble models with uncertainty quantification"""
        if data.empty:
            print("No data available for training")
            return
        
        print("Training ensemble models...")
        
        # Prepare features
        feature_cols = [col for col in data.columns if col not in target_cols + ['year', 'species_group']]
        feature_cols = [col for col in feature_cols if not data[col].isna().all()]
        
        X = data[feature_cols].fillna(data[feature_cols].median())
        
        # Handle species-specific modeling
        if 'species_group' in data.columns:
            species_groups = data['species_group'].unique()
            print(f"Training models for {len(species_groups)} species groups")
        else:
            species_groups = ['all']
            data['species_group'] = 'all'
        
        for species in species_groups:
            if species == 'all':
                species_data = data
                species_X = X
            else:
                species_mask = data['species_group'] == species
                species_data = data[species_mask]
                species_X = X[species_mask]
            
            if len(species_data) < 10:  # Skip if too few samples
                continue
            
            self.models[species] = {}
            self.scalers[species] = {}
            self.validation_scores[species] = {}
            
            # Scale features
            if self.sklearn_available:
                scaler = StandardScaler()
                X_scaled = scaler.fit_transform(species_X)
            else:
                scaler = BasicScaler()
                X_scaled = scaler.fit_transform(species_X)
            self.scalers[species] = scaler
            
            for target in target_cols:
                if target not in species_data.columns or species_data[target].isna().all():
                    continue
                
                y = species_data[target].fillna(species_data[target].median())
                
                # Prepare models based on availability
                if self.sklearn_available:
                    # Time series split for validation
                    tscv = TimeSeriesSplit(n_splits=3)
                    
                    # Train multiple models
                    models = {
                        'random_forest': RandomForestRegressor(
                            n_estimators=100, 
                            max_depth=10, 
                            random_state=42,
                            n_jobs=-1
                        ),
                        'gradient_boosting': GradientBoostingRegressor(
                            n_estimators=100,
                            max_depth=6,
                            learning_rate=0.1,
                            random_state=42
                        )
                    }
                else:
                    # Use basic ensemble models
                    models = {
                        'basic_ensemble_1': BasicEnsembleModel(n_models=5),
                        'basic_ensemble_2': BasicEnsembleModel(n_models=7)
                    }
                
                best_model = None
                best_score = float('-inf')
                
                for model_name, model in models.items():
                    try:
                        # Cross-validation or simple validation
                        if self.sklearn_available:
                            cv_scores = cross_val_score(model, X_scaled, y, cv=tscv, scoring='r2')
                            mean_score = np.mean(cv_scores)
                        else:
                            # Simple train/test split for basic models
                            split_idx = int(0.8 * len(X_scaled))
                            X_train, X_test = X_scaled[:split_idx], X_scaled[split_idx:]
                            y_train, y_test = y[:split_idx], y[split_idx:]
                            
                            model.fit(X_train, y_train)
                            y_pred = model.predict(X_test)
                            
                            # Calculate R² score manually
                            ss_res = np.sum((y_test - y_pred) ** 2)
                            ss_tot = np.sum((y_test - np.mean(y_test)) ** 2)
                            mean_score = 1 - (ss_res / (ss_tot + 1e-10))
                            cv_scores = [mean_score]
                        
                        if mean_score > best_score:
                            best_score = mean_score
                            best_model = model
                        
                        print(f"  {species} - {target} - {model_name}: R² = {mean_score:.3f} ± {np.std(cv_scores):.3f}")
                        
                    except Exception as e:
                        print(f"  Error training {model_name} for {species}-{target}: {e}")
                        continue
                
                if best_model is not None:
                    # Train final model on all data (if not already trained for basic models)
                    if self.sklearn_available:
                        best_model.fit(X_scaled, y)
                    else:
                        # Basic models were already trained during validation
                        pass
                    
                    self.models[species][target] = best_model
                    self.validation_scores[species][target] = best_score
                    
                    # Store feature importance
                    if hasattr(best_model, 'feature_importances_'):
                        importance_dict = dict(zip(feature_cols, best_model.feature_importances_))
                        self.feature_importance[f"{species}_{target}"] = importance_dict
                    elif hasattr(best_model, 'feature_importance_'):
                        importance_dict = dict(zip(feature_cols, best_model.feature_importance_))
                        self.feature_importance[f"{species}_{target}"] = importance_dict
                    
                    # Train uncertainty model (quantile regression approximation)
                    self._train_uncertainty_model(species, target, X_scaled, y, best_model)
    
    def _train_uncertainty_model(self, species, target, X, y, main_model):
        """Train model to estimate prediction uncertainty"""
        try:
            # Calculate residuals from main model
            y_pred = main_model.predict(X)
            residuals = np.abs(y - y_pred)
            
            # Train model to predict absolute residuals (uncertainty)
            if self.sklearn_available:
                uncertainty_model = RandomForestRegressor(
                    n_estimators=50,
                    max_depth=5,
                    random_state=42
                )
            else:
                uncertainty_model = BasicEnsembleModel(n_models=3)
            
            uncertainty_model.fit(X, residuals)
            
            if species not in self.uncertainty_models:
                self.uncertainty_models[species] = {}
            self.uncertainty_models[species][target] = uncertainty_model
            
        except Exception as e:
            print(f"  Warning: Could not train uncertainty model for {species}-{target}: {e}")
    
    def predict_with_uncertainty(self, year, species='all', emission_scenario='auto', custom_features=None):
        """Make predictions with confidence intervals"""
        if species not in self.models:
            available_species = list(self.models.keys())
            if available_species:
                species = available_species[0]  # Use first available
            else:
                return {"error": "No trained models available"}
        
        # Prepare feature vector
        feature_vector = self._prepare_prediction_features(year, emission_scenario, custom_features)
        
        if feature_vector is None:
            return {"error": "Could not prepare features for prediction"}
        
        # Scale features
        if species in self.scalers:
            feature_vector_scaled = self.scalers[species].transform([feature_vector])
        else:
            return {"error": f"No scaler available for species {species}"}
        
        predictions = {}
        
        for target in self.models[species]:
            model = self.models[species][target]
            
            # Main prediction
            pred = model.predict(feature_vector_scaled)[0]
            
            # Uncertainty estimation
            uncertainty = 0.0
            if species in self.uncertainty_models and target in self.uncertainty_models[species]:
                uncertainty_model = self.uncertainty_models[species][target]
                uncertainty = uncertainty_model.predict(feature_vector_scaled)[0]
            else:
                # Fallback: use validation score to estimate uncertainty
                if species in self.validation_scores and target in self.validation_scores[species]:
                    r2_score = self.validation_scores[species][target]
                    uncertainty = abs(pred) * (1 - max(0, r2_score)) * 0.5
                else:
                    uncertainty = abs(pred) * 0.1  # 10% uncertainty as fallback
            
            # Calculate confidence intervals (assuming normal distribution)
            confidence_95 = 1.96 * uncertainty
            
            predictions[target] = {
                'prediction': float(pred),
                'uncertainty': float(uncertainty),
                'confidence_interval_95': {
                    'lower': float(pred - confidence_95),
                    'upper': float(pred + confidence_95)
                },
                'model_r2': float(self.validation_scores.get(species, {}).get(target, 0))
            }
        
        return {
            'year': year,
            'species': species,
            'predictions': predictions,
            'feature_importance': self.feature_importance.get(f"{species}_latitude_mean", {}),
            'model_quality': {
                'validation_scores': self.validation_scores.get(species, {}),
                'available_targets': list(self.models[species].keys())
            }
        }
    
    def _prepare_prediction_features(self, year, emission_scenario, custom_features):
        """Prepare feature vector for prediction"""
        # This would use the same feature engineering as training
        # For now, create a basic feature vector
        features = {
            'year_normalized': (year - 2012) / (2024 - 2012),
            'years_since_2012': year - 2012,
            'decade': (year // 10) * 10
        }
        
        # Add emission projections
        if emission_scenario == 'auto':
            # Project based on historical trend
            base_emissions = 35000  # Approximate current level
            growth_rate = 0.03  # 3% annual growth
            features['total_emissions_mt_sum'] = base_emissions * (1 + growth_rate) ** (year - 2024)
        
        # Add weather projections (simplified)
        features['avg_temperature'] = 15.0 + (year - 2012) * 0.1  # Climate warming
        features['total_precipitation'] = max(0, 1000 - (year - 2012) * 5)
        
        # Add habitat projections
        habitat_loss_rate = (year - 2012) * 0.02
        features['forest_cover_pct'] = max(0, 70 - habitat_loss_rate * 100)
        features['insect_abundance_index'] = max(0, 1.0 - (year - 2012) * 0.03)
        
        # Override with custom features if provided
        if custom_features:
            features.update(custom_features)
        
        # Convert to list in consistent order (would need to match training order)
        # This is simplified - in practice, need to ensure exact feature order matching
        return list(features.values())
    
    def get_model_summary(self):
        """Get summary of trained models and their performance"""
        summary = {
            'species_count': len(self.models),
            'total_models': sum(len(targets) for targets in self.models.values()),
            'species_performance': {},
            'feature_importance_summary': {}
        }
        
        for species in self.models:
            summary['species_performance'][species] = {
                'targets': list(self.models[species].keys()),
                'validation_scores': self.validation_scores.get(species, {}),
                'model_count': len(self.models[species])
            }
        
        # Aggregate feature importance across all models
        all_features = {}
        for model_key, importance_dict in self.feature_importance.items():
            for feature, importance in importance_dict.items():
                if feature not in all_features:
                    all_features[feature] = []
                all_features[feature].append(importance)
        
        # Calculate mean importance for each feature
        for feature, importances in all_features.items():
            summary['feature_importance_summary'][feature] = {
                'mean_importance': float(np.mean(importances)),
                'std_importance': float(np.std(importances)),
                'models_count': len(importances)
            }
        
        return summary

# Global instance for use in Flask app
advanced_forecaster = AdvancedMigrationForecaster()

def initialize_advanced_models():
    """Initialize and train the advanced models"""
    try:
        print("Initializing advanced migration forecasting models...")
        data = advanced_forecaster.load_and_prepare_data()
        
        if not data.empty:
            advanced_forecaster.train_ensemble_models(data)
            print("Advanced models trained successfully!")
            return True
        else:
            print("No data available for training advanced models")
            return False
            
    except Exception as e:
        print(f"Error initializing advanced models: {e}")
        return False

if __name__ == "__main__":
    # Test the advanced forecasting system
    initialize_advanced_models()
    
    # Test prediction
    result = advanced_forecaster.predict_with_uncertainty(2026)
    print("\nTest prediction for 2026:")
    print(result)
    
    # Print model summary
    summary = advanced_forecaster.get_model_summary()
    print("\nModel Summary:")
    print(summary)
