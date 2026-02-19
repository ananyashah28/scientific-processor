# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: MIT-0

import json
import unittest
from unittest.mock import patch
from datetime import datetime
from typing import Any

from src.api.processor import lambda_handler, process_data


class TestProcessor(unittest.TestCase):

    def test_health_check(self) -> None:
        """Test health check endpoint"""
        event = {
            'operation_type': 'health'
        }
        
        response = lambda_handler(event, {})
        
        assert response['status'] == 'healthy'
        assert 'numpy_version' in response
        assert response['python_version'] == '3.12'
    
    def test_process_stats(self) -> None:
        """Test statistical processing"""
        event = {
            'operation_type': 'process',
            'data': [1, 2, 3, 4, 5],
            'operation': 'stats'
        }
        
        response = lambda_handler(event, {})
        
        assert response['operation'] == 'stats'
        assert response['input_size'] == 5
        assert 'result' in response
        assert response['result']['mean'] == 3.0
        assert response['result']['sum'] == 15.0

    def test_process_data_stats(self) -> None:
        """Test process_data function directly"""
        data = [1, 2, 3, 4, 5]
        result = process_data(data, 'stats')
        
        assert result['mean'] == 3.0
        assert result['median'] == 3.0
        assert result['sum'] == 15.0
        assert result['min'] == 1.0
        assert result['max'] == 5.0

    def test_invalid_operation(self) -> None:
        """Test invalid operation handling"""
        event = {
            'operation_type': 'process',
            'data': [1, 2, 3],
            'operation': 'invalid'
        }
        
        response = lambda_handler(event, {})
        
        assert 'error' in response

    @patch('src.api.processor.s3_client')
    def test_s3_list_buckets(self, mock_s3: Any) -> None:
        """Test S3 list buckets"""
        mock_s3.list_buckets.return_value = {
            'Buckets': [{'Name': 'test-bucket', 'CreationDate': datetime(2023, 1, 1)}]
        }
        
        event = {
            'operation_type': 's3_list_buckets'
        }
        
        response = lambda_handler(event, {})
        
        assert 'buckets' in response
        assert len(response['buckets']) == 1
        assert response['buckets'][0]['name'] == 'test-bucket'
