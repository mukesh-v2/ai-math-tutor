# src/train_ai_models.py
"""
Train AI models from historical data (FIXED - handles NaN values)
"""
import pandas as pd
import numpy as np
from pathlib import Path
from database import db
from ai_models import (
    bkt_model,
    performance_predictor,
    student_clusterer
)
import config

def load_training_data(csv_path):
    """Load training data from CSV"""
    print(f"Loading data from {csv_path}...")
    
    try:
        df = pd.read_csv(csv_path)
        print(f"✓ Loaded {len(df):,} records")
        return df
    except Exception as e:
        print(f"✗ Error loading data: {e}")
        return None

def train_bkt_model(df):
    """Train Bayesian Knowledge Tracing model"""
    print("\n" + "="*60)
    print("Training BKT Model...")
    print("="*60)
    
    # Group by student and skill
    for idx, row in df.iterrows():
        student_id = str(row.get('user_id', row.get('student_id', 'unknown')))
        skill = row.get('topic', row.get('skill_name', 'unknown'))
        is_correct = bool(row.get('correct', False))
        
        # Update BKT
        bkt_model.update(student_id, skill, is_correct)
        
        if (idx + 1) % 10000 == 0:
            print(f"  Processed {idx+1:,} records...")
    
    print(f"✓ BKT model trained on {len(df):,} interactions")
    print(f"  Tracking {len(bkt_model.knowledge_states)} student-skill pairs")

def train_performance_predictor(df):
    """Train ML performance prediction model (WITH NaN HANDLING)"""
    print("\n" + "="*60)
    print("Training Performance Predictor...")
    print("="*60)
    
    # Prepare features
    X_list = []
    y_list = []
    
    # Group by student
    student_ids = df['user_id'].unique()
    print(f"  Processing {len(student_ids):,} students...")
    
    for idx, student_id in enumerate(student_ids):
        student_df = df[df['user_id'] == student_id].sort_values('timestamp') if 'timestamp' in df.columns else df[df['user_id'] == student_id]
        
        # Skip if too few attempts
        if len(student_df) < 5:
            continue
        
        # Create features for each attempt (except first 3)
        for i in range(3, len(student_df)):
            recent = student_df.iloc[max(0, i-10):i]
            current = student_df.iloc[i]
            
            # Extract features with NaN handling
            recent_accuracy = recent['correct'].mean()
            if pd.isna(recent_accuracy):
                recent_accuracy = 0.5
            
            # Topic mastery
            topic_mask = recent['topic'] == current['topic'] if 'topic' in df.columns else pd.Series([True] * len(recent))
            topic_mastery = recent[topic_mask]['correct'].mean() if topic_mask.any() else 0.5
            if pd.isna(topic_mastery):
                topic_mastery = 0.5
            
            # Avg time
            avg_time = recent['time_spent_seconds'].mean() if 'time_spent_seconds' in df.columns else 60
            if pd.isna(avg_time) or avg_time <= 0:
                avg_time = 60
            
            # Avg hints
            avg_hints = recent['hint_count'].mean() if 'hint_count' in df.columns else 0
            if pd.isna(avg_hints):
                avg_hints = 0
            
            # Difficulty encoding
            difficulty_map = {'Beginner': 0, 'Intermediate': 1, 'Advanced': 2}
            difficulty_num = difficulty_map.get(current.get('difficulty', 'Intermediate'), 1)
            
            # Consecutive correct/incorrect
            recent_results = recent['correct'].tail(5).tolist()
            consecutive_correct = 0
            consecutive_incorrect = 0
            for result in reversed(recent_results):
                if pd.isna(result):
                    break
                if result:
                    consecutive_correct += 1
                    consecutive_incorrect = 0
                else:
                    consecutive_incorrect += 1
                    consecutive_correct = 0
                if consecutive_correct > 0 or consecutive_incorrect > 0:
                    break
            
            # Session accuracy
            session_accuracy = recent['correct'].tail(5).mean()
            if pd.isna(session_accuracy):
                session_accuracy = recent_accuracy
            
            # Create feature vector
            features = [
                recent_accuracy,           # recent_accuracy
                topic_mastery,             # topic_mastery
                avg_time,                  # avg_time
                avg_hints,                 # avg_hints
                len(recent),               # total_attempts
                difficulty_num,            # difficulty_num
                0,                         # time_since_last (placeholder)
                consecutive_correct,       # consecutive_correct
                consecutive_incorrect,     # consecutive_incorrect
                session_accuracy           # session_accuracy
            ]
            
            # Validate features - skip if any NaN
            if any(pd.isna(f) or (isinstance(f, float) and np.isinf(f)) for f in features):
                continue
            
            X_list.append(features)
            y_list.append(int(current['correct']))
        
        # Progress indicator
        if (idx + 1) % 500 == 0:
            print(f"    Processed {idx+1:,}/{len(student_ids):,} students...")
    
    if not X_list:
        print("✗ Insufficient data for training")
        return
    
    X = np.array(X_list)
    y = np.array(y_list)
    
    # Final NaN check
    nan_mask = np.isnan(X).any(axis=1)
    if nan_mask.any():
        print(f"  Removing {nan_mask.sum()} samples with NaN values...")
        X = X[~nan_mask]
        y = y[~nan_mask]
    
    # Infinite value check
    inf_mask = np.isinf(X).any(axis=1)
    if inf_mask.any():
        print(f"  Removing {inf_mask.sum()} samples with infinite values...")
        X = X[~inf_mask]
        y = y[~inf_mask]
    
    if len(X) == 0:
        print("✗ No valid samples after cleaning")
        return
    
    print(f"  Training on {len(X):,} clean samples...")
    performance_predictor.train(X, y)
    
    # Show feature importance
    importance = performance_predictor.get_feature_importance()
    print("\n  Top Features:")
    for feat, score in list(importance.items())[:5]:
        print(f"    {feat}: {score:.4f}")

def train_student_clusterer(df):
    """Train student clustering model"""
    print("\n" + "="*60)
    print("Training Student Clusterer...")
    print("="*60)
    
    # Aggregate student metrics
    student_stats = []
    
    for student_id in df['user_id'].unique():
        student_df = df[df['user_id'] == student_id]
        
        if len(student_df) < 5:
            continue
        
        # Calculate metrics with NaN handling
        overall_accuracy = student_df['correct'].mean()
        avg_time = student_df['time_spent_seconds'].mean() if 'time_spent_seconds' in df.columns else 60
        avg_hints = student_df['hint_count'].mean() if 'hint_count' in df.columns else 0
        
        # Skip if NaN
        if pd.isna(overall_accuracy) or pd.isna(avg_time) or pd.isna(avg_hints):
            continue
        
        # Replace invalid values
        if avg_time <= 0 or avg_time > 1000:
            avg_time = 60
        
        stats = {
            'student_id': student_id,
            'overall_accuracy': overall_accuracy,
            'avg_time': avg_time,
            'avg_hints': avg_hints,
            'total_attempts': len(student_df)
        }
        
        student_stats.append(stats)
    
    student_df_agg = pd.DataFrame(student_stats)
    
    print(f"  Clustering {len(student_df_agg)} students...")
    student_clusterer.train(student_df_agg)
    
    # Show cluster profiles
    print("\n  Cluster Profiles:")
    for i in range(student_clusterer.n_clusters):
        profile = student_clusterer.get_cluster_profile(i)
        print(f"\n    Cluster {i}: {profile.get('profile_name', 'Unknown')}")
        print(f"      Size: {profile.get('size', 0)} students")
        print(f"      Avg Accuracy: {profile.get('avg_accuracy', 0):.2%}")
        print(f"      Avg Time: {profile.get('avg_time', 0):.1f}s")

def save_models():
    """Save all trained models"""
    print("\n" + "="*60)
    print("Saving Models...")
    print("="*60)
    
    models_dir = config.MODELS_DIR
    models_dir.mkdir(exist_ok=True)
    
    bkt_model.save(models_dir / 'bkt_model.pkl')
    print("✓ Saved BKT model")
    
    performance_predictor.save(models_dir / 'performance_predictor.pkl')
    print("✓ Saved Performance Predictor")
    
    student_clusterer.save(models_dir / 'student_clusterer.pkl')
    print("✓ Saved Student Clusterer")

def main():
    """Main training pipeline"""
    print("="*60)
    print("🤖 AI MODEL TRAINING PIPELINE")
    print("="*60)
    
    # Check for training data
    data_path = config.DATA_DIR / 'assistments_preprocessed.csv'
    
    if not data_path.exists():
        print(f"\n✗ Training data not found at: {data_path}")
        print("\nPlease place your dataset at:")
        print(f"  {data_path}")
        print("\nOr update the path in this script.")
        return
    
    # Load data
    df = load_training_data(data_path)
    
    if df is None:
        return
    
    # Standardize column names
    column_mapping = {
        'user_id': 'student_id',
        'correct': 'correct',
        'ms_first_response': 'time_spent_seconds',
        'hint_count': 'hint_count',
        'skill_name': 'topic'
    }
    
    # Rename if needed
    for old_col, new_col in column_mapping.items():
        if old_col in df.columns and new_col not in df.columns:
            df[new_col] = df[old_col]
    
    # Convert time if needed
    if 'ms_first_response' in df.columns and 'time_spent_seconds' not in df.columns:
        df['time_spent_seconds'] = df['ms_first_response'] / 1000
    
    # Clean data
    print("\nCleaning data...")
    original_len = len(df)
    
    # Remove rows with critical NaN values
    df = df.dropna(subset=['user_id', 'correct'])
    
    # Fill NaN in other columns
    if 'time_spent_seconds' in df.columns:
        df['time_spent_seconds'] = df['time_spent_seconds'].fillna(60)
    if 'hint_count' in df.columns:
        df['hint_count'] = df['hint_count'].fillna(0)
    
    print(f"  Removed {original_len - len(df):,} rows with missing critical data")
    print(f"  Working with {len(df):,} clean records")
    
    # Train models
    try:
        train_bkt_model(df)
    except Exception as e:
        print(f"✗ BKT training failed: {e}")
    
    try:
        train_performance_predictor(df)
    except Exception as e:
        print(f"✗ Performance predictor training failed: {e}")
        import traceback
        traceback.print_exc()
    
    try:
        train_student_clusterer(df)
    except Exception as e:
        print(f"✗ Clustering training failed: {e}")
    
    # Save models
    save_models()
    
    print("\n" + "="*60)
    print("✅ TRAINING COMPLETE!")
    print("="*60)
    print("\nModels saved to:", config.MODELS_DIR)
    print("\nYou can now run the app with trained AI models:")
    print("  streamlit run src/app.py")

if __name__ == "__main__":
    main()
