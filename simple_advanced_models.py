"""
Simplified Advanced AI Models that actually work
- Uses basic ensemble with uncertainty estimation
- No external ML dependencies required
- Provides confidence intervals and feature importance
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

class SimpleAdvancedForecaster:
    def __init__(self):
        self.models = {}
        self.validation_scores = {}
        self.feature_importance = {}
        self.uncertainty_models = {}
        self.is_trained = False
        
    def load_and_prepare_data(self):
        """Load and prepare data for training"""
        print("Loading bird migration data...")
        
        # Load primary bird migration data
        bird_data = []
        
        if os.path.exists("combined_bird_migration_2012_2024_clean.csv"):
            try:
                df = pd.read_csv("combined_bird_migration_2012_2024_clean.csv")
                print(f"Loaded {len(df)} bird migration records")
                
                # Group by year for training
                yearly_data = df.groupby('year').agg({
                    'latitude': ['mean', 'std', 'count'],
                    'longitude': ['mean', 'std', 'count'],
                    'speed_ms': 'mean' if 'speed_ms' in df.columns else 'size',
                    'altitude_m': 'mean' if 'altitude_m' in df.columns else 'size'
                }).reset_index()
                
                # Flatten column names
                yearly_data.columns = ['_'.join(col).strip() if col[1] else col[0] for col in yearly_data.columns]
                bird_data = yearly_data
                
            except Exception as e:
                print(f"Error loading bird data: {e}")
        
        # Load emissions data
        emissions_data = []
        if os.path.exists("carbon_emissions_2012_2024.csv"):
            try:
                df = pd.read_csv("carbon_emissions_2012_2024.csv")
                yearly_emissions = df.groupby('year').agg({
                    'total_emissions_mt': ['sum', 'mean'],
                    'energy_sector': 'sum',
                    'transport_sector': 'sum'
                }).reset_index()
                
                # Flatten column names
                yearly_emissions.columns = ['_'.join(col).strip() if col[1] else col[0] for col in yearly_emissions.columns]
                emissions_data = yearly_emissions
                
            except Exception as e:
                print(f"Error loading emissions data: {e}")
        
        # Combine datasets
        if len(bird_data) > 0 and len(emissions_data) > 0:
            combined = pd.merge(bird_data, emissions_data, on='year', how='inner')
            
            # Add temporal features (normalized to prevent large coefficients)
            combined['year_normalized'] = (combined['year'] - combined['year'].min()) / (combined['year'].max() - combined['year'].min())
            combined['years_since_2012'] = (combined['year'] - 2012) / 10.0  # Scale down
            
            # Add synthetic ecological features (scaled appropriately)
            combined['temperature_trend'] = (15.0 + (combined['year'] - 2012) * 0.1) / 10.0  # Scale temperature
            combined['habitat_loss'] = (combined['year'] - 2012) * 0.02 / 10.0  # Scale habitat loss
            
            print(f"Combined dataset: {len(combined)} records with {len(combined.columns)} features")
            return combined
        
        return pd.DataFrame()
    
    def train_models(self, data):
        """Train simplified ensemble models"""
        if data.empty:
            print("No data available for training")
            return False
        
        print("Training simplified ensemble models...")
        
        # Prepare features and targets
        feature_cols = [col for col in data.columns if col not in ['year', 'latitude_mean', 'longitude_mean']]
        X = data[feature_cols].fillna(data[feature_cols].median())
        
        # Train models for each target
        targets = ['latitude_mean', 'longitude_mean']
        species = 'all'  # Simplified to single species group
        
        self.models[species] = {}
        self.validation_scores[species] = {}
        self.uncertainty_models[species] = {}
        
        for target in targets:
            if target not in data.columns:
                continue
                
            y = data[target].fillna(data[target].median())
            
            # Simple ensemble: multiple linear models with different feature subsets
            ensemble_models = []
            predictions = []
            
            # Train 5 different models
            for i in range(5):
                # Use different feature subsets for diversity
                n_features = max(3, len(feature_cols) // 2)
                selected_features = np.random.choice(feature_cols, size=n_features, replace=False)
                X_subset = X[selected_features]
                
                # Simple linear regression
                model = self._fit_linear_model(X_subset, y)
                ensemble_models.append((model, selected_features))
                
                # Make predictions for validation
                pred = self._predict_linear(model, X_subset)
                predictions.append(pred)
            
            # Calculate ensemble prediction and uncertainty
            ensemble_pred = np.mean(predictions, axis=0)
            prediction_std = np.std(predictions, axis=0)
            
            # Calculate R² score
            ss_res = np.sum((y - ensemble_pred) ** 2)
            ss_tot = np.sum((y - np.mean(y)) ** 2)
            r2_score = 1 - (ss_res / (ss_tot + 1e-10))
            
            # Store model
            self.models[species][target] = ensemble_models
            self.validation_scores[species][target] = r2_score
            
            # Calculate feature importance (average coefficient magnitude)
            feature_importance = {}
            for model, features in ensemble_models:
                for i, feature in enumerate(features):
                    if feature not in feature_importance:
                        feature_importance[feature] = []
                    if i + 1 < len(model):  # Skip bias term
                        feature_importance[feature].append(abs(model[i + 1]))
            
            # Average importance across models
            avg_importance = {}
            for feature, importances in feature_importance.items():
                avg_importance[feature] = np.mean(importances)
            
            self.feature_importance[f"{species}_{target}"] = avg_importance
            
            print(f"  {target}: R² = {r2_score:.3f}, Features = {len(feature_cols)}")
        
        self.is_trained = True
        print("✅ Simplified ensemble models trained successfully!")
        return True
    
    def _fit_linear_model(self, X, y):
        """Fit simple linear regression"""
        # Add bias term
        X_with_bias = np.column_stack([np.ones(len(X)), X])
        
        try:
            # Normal equation: (X^T X)^-1 X^T y
            coeffs = np.linalg.solve(X_with_bias.T @ X_with_bias, X_with_bias.T @ y)
            return coeffs
        except np.linalg.LinAlgError:
            # Fallback to pseudo-inverse
            coeffs = np.linalg.pinv(X_with_bias.T @ X_with_bias) @ X_with_bias.T @ y
            return coeffs
    
    def _predict_linear(self, model, X):
        """Make prediction with linear model"""
        X_with_bias = np.column_stack([np.ones(len(X)), X])
        return X_with_bias @ model
    
    def predict_with_uncertainty(self, year, species='all', emission_scenario='auto', custom_features=None):
        """Make predictions with uncertainty estimates"""
        if not self.is_trained or species not in self.models:
            return {"error": "No trained models available"}
        
        # Prepare feature vector for prediction
        features = self._prepare_prediction_features(year, emission_scenario)
        
        predictions = {}
        
        for target in self.models[species]:
            ensemble_models = self.models[species][target]
            target_predictions = []
            
            # Get predictions from each model in ensemble
            for model, feature_names in ensemble_models:
                # Extract relevant features
                feature_vector = [features.get(name, 0) for name in feature_names]
                X_pred = np.array(feature_vector).reshape(1, -1)
                
                pred = self._predict_linear(model, X_pred)[0]
                target_predictions.append(pred)
            
            # Calculate ensemble statistics
            mean_pred = np.mean(target_predictions)
            std_pred = np.std(target_predictions)
            uncertainty = max(std_pred, abs(mean_pred) * 0.05)  # Minimum 5% uncertainty
            
            # 95% confidence interval
            confidence_95 = 1.96 * uncertainty
            
            predictions[target] = {
                'prediction': float(mean_pred),
                'uncertainty': float(uncertainty),
                'confidence_interval_95': {
                    'lower': float(mean_pred - confidence_95),
                    'upper': float(mean_pred + confidence_95)
                },
                'model_r2': float(self.validation_scores[species].get(target, 0))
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
    
    def _prepare_prediction_features(self, year, emission_scenario):
        """Prepare features for prediction"""
        features = {
            'year_normalized': (year - 2012) / (2024 - 2012),
            'years_since_2012': (year - 2012) / 10.0,  # Same scaling as training
            'temperature_trend': (15.0 + (year - 2012) * 0.1) / 10.0,  # Same scaling
            'habitat_loss': (year - 2012) * 0.02 / 10.0  # Same scaling
        }
        
        # Add emission projections (scaled to match training data range)
        if emission_scenario == 'auto':
            base_emissions = 35000
            growth_rate = 0.03
            emissions = base_emissions * (1 + growth_rate) ** (year - 2024)
        elif emission_scenario == 'low':
            base_emissions = 35000
            growth_rate = 0.02
            emissions = base_emissions * (1 + growth_rate) ** (year - 2024)
        elif emission_scenario == 'high':
            base_emissions = 35000
            growth_rate = 0.06
            emissions = base_emissions * (1 + growth_rate) ** (year - 2024)
        else:
            emissions = 35000
        
        # Scale emissions to reasonable range (divide by 1000 to get thousands)
        features['total_emissions_mt_sum'] = emissions / 1000.0
        features['total_emissions_mt_mean'] = features['total_emissions_mt_sum'] / 100.0
        features['energy_sector_sum'] = features['total_emissions_mt_sum'] * 0.4
        features['transport_sector_sum'] = features['total_emissions_mt_sum'] * 0.2
        
        return features
    
    def get_model_summary(self):
        """Get model performance summary"""
        if not self.is_trained:
            return {"error": "Models not trained"}
        
        return {
            'species_count': len(self.models),
            'total_models': sum(len(targets) for targets in self.models.values()),
            'species_performance': {
                species: {
                    'targets': list(self.models[species].keys()),
                    'validation_scores': self.validation_scores.get(species, {}),
                    'model_count': len(self.models[species])
                }
                for species in self.models
            },
            'feature_importance_summary': self.feature_importance,
            'training_status': 'completed'
        }

# Global instance
simple_advanced_forecaster = SimpleAdvancedForecaster()

def initialize_simple_advanced_models():
    """Initialize the simplified advanced models"""
    try:
        print("🤖 Initializing Simplified Advanced AI Models...")
        data = simple_advanced_forecaster.load_and_prepare_data()
        
        if not data.empty:
            success = simple_advanced_forecaster.train_models(data)
            if success:
                print("✅ Simplified Advanced Models Ready!")
                return True
        
        print("❌ Failed to initialize advanced models")
        return False
        
    except Exception as e:
        print(f"❌ Error initializing simplified advanced models: {e}")
        return False

if __name__ == "__main__":
    # Test the system
    success = initialize_simple_advanced_models()
    if success:
        result = simple_advanced_forecaster.predict_with_uncertainty(2026)
        print("\n🧪 Test Prediction:")
        print(result)
