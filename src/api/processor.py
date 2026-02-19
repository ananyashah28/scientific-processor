# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: MIT-0

import json
import sys
import boto3
from botocore.config import Config
import numpy as np
from typing import Any

# Modern AWS SDK pattern with explicit configuration
s3_config = Config(
    region_name=None,  # Uses default region from environment
    retries={
        'max_attempts': 3,
        'mode': 'standard'
    }
)
s3_client = boto3.client('s3', config=s3_config)

def lambda_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    """
    Lambda handler for scientific data processing and S3 read operations
    Direct invocation without API Gateway
    
    Args:
        event: Lambda event containing operation type and parameters
        context: Lambda context object
        
    Returns:
        Response dictionary with operation results or error information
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

def process_data(data: list[int | float], operation: str) -> dict[str, Any]:
    """
    Process numerical data using NumPy operations
    
    Args:
        data: List of numerical values to process
        operation: Type of operation ('stats', 'normalize', 'percentiles')
        
    Returns:
        Dictionary containing processed results
        
    Raises:
        ValueError: If operation is not supported
    """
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

def list_s3_buckets() -> dict[str, Any]:
    """
    List S3 buckets (read-only)
    
    Returns:
        Dictionary containing list of buckets with metadata or error information
    """
    try:
        response = s3_client.list_buckets()
        buckets = [{'name': b['Name'], 'created': b['CreationDate'].isoformat()} 
                  for b in response['Buckets']]
        return {'buckets': buckets, 'count': len(buckets)}
    except Exception as e:
        return {'error': str(e)}

def list_s3_objects(bucket: str, max_keys: int = 10) -> dict[str, Any]:
    """
    List S3 objects in bucket (read-only)
    
    Args:
        bucket: S3 bucket name
        max_keys: Maximum number of keys to return (default: 10)
        
    Returns:
        Dictionary containing list of objects with metadata or error information
    """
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

def get_s3_object_info(bucket: str, key: str) -> dict[str, Any]:
    """
    Get S3 object metadata (read-only)
    
    Args:
        bucket: S3 bucket name
        key: S3 object key
        
    Returns:
        Dictionary containing object metadata or error information
    """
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
