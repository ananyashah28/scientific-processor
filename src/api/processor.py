# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: MIT-0

import json
import sys
import boto3
import numpy as np
from typing import Dict, List, Union

# AWS SDK v1 - S3 client
s3_client = boto3.client('s3')

def lambda_handler(event, context):
    """
    Lambda handler for scientific data processing and S3 read operations
    Direct invocation without API Gateway
    """
    
    try:
        # Get operation type from event
        operation_type = event.get('operation_type', 'health')
        
        if operation_type == 'health':
            return {
                'status': 'healthy',
                'numpy_version': np.__version__,
                'python_version': f"{sys.version_info.major}.{sys.version_info.minor}"
            }
            
        elif operation_type == 'process':
            data = event.get('data', [])
            operation = event.get('operation', 'stats')
            
            if not data:
                return {'error': 'No data provided'}
                
            result = process_data(data, operation)
            return {
                'operation': operation,
                'input_size': len(data),
                'result': result
            }
            
        elif operation_type == 's3_list_buckets':
            return list_s3_buckets()
            
        elif operation_type == 's3_list_objects':
            bucket = event.get('bucket')
            if not bucket:
                return {'error': 'bucket parameter required'}
            return list_s3_objects(bucket)
            
        elif operation_type == 's3_get_object':
            bucket = event.get('bucket')
            key = event.get('key')
            if not bucket or not key:
                return {'error': 'bucket and key parameters required'}
            return get_s3_object_info(bucket, key)
            
        else:
            return {'error': f'Unsupported operation_type: {operation_type}'}
            
    except Exception as e:
        return {'error': str(e)}

def process_data(data: List[Union[int, float]], operation: str) -> Dict:
    """Process numerical data using NumPy operations"""
    arr = np.array(data, dtype=float)
    
    if operation == 'stats':
        return {
            'mean': float(np.mean(arr)),
            'median': float(np.median(arr)),
            'std': float(np.std(arr)),
            'min': float(np.min(arr)),
            'max': float(np.max(arr)),
            'sum': float(np.sum(arr))
        }
    elif operation == 'normalize':
        normalized = (arr - np.mean(arr)) / np.std(arr)
        return {
            'normalized_data': normalized.tolist(),
            'original_mean': float(np.mean(arr)),
            'original_std': float(np.std(arr))
        }
    elif operation == 'percentiles':
        return {
            'p25': float(np.percentile(arr, 25)),
            'p50': float(np.percentile(arr, 50)),
            'p75': float(np.percentile(arr, 75)),
            'p90': float(np.percentile(arr, 90)),
            'p95': float(np.percentile(arr, 95))
        }
    else:
        raise ValueError(f"Unsupported operation: {operation}")

def list_s3_buckets() -> Dict:
    """List S3 buckets (read-only)"""
    try:
        response = s3_client.list_buckets()
        buckets = [{'name': b['Name'], 'created': b['CreationDate'].isoformat()} 
                  for b in response['Buckets']]
        return {'buckets': buckets, 'count': len(buckets)}
    except Exception as e:
        return {'error': str(e)}

def list_s3_objects(bucket: str, max_keys: int = 10) -> Dict:
    """List S3 objects in bucket (read-only)"""
    try:
        response = s3_client.list_objects_v2(Bucket=bucket, MaxKeys=max_keys)
        objects = []
        if 'Contents' in response:
            objects = [{'key': obj['Key'], 'size': obj['Size'], 
                       'modified': obj['LastModified'].isoformat()} 
                      for obj in response['Contents']]
        return {'bucket': bucket, 'objects': objects, 'count': len(objects)}
    except Exception as e:
        return {'error': str(e)}

def get_s3_object_info(bucket: str, key: str) -> Dict:
    """Get S3 object metadata (read-only)"""
    try:
        response = s3_client.head_object(Bucket=bucket, Key=key)
        return {
            'bucket': bucket,
            'key': key,
            'size': response['ContentLength'],
            'modified': response['LastModified'].isoformat(),
            'content_type': response.get('ContentType', 'unknown')
        }
    except Exception as e:
        return {'error': str(e)}
