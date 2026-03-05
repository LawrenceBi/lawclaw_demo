import pytest
import json
from app.service import app, get_db_connection
from unittest.mock import patch, MagicMock


@pytest.fixture
def client():
    """Create test client"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def mock_db_cursor():
    """Mock database cursor with sample data"""
    cursor = MagicMock()
    cursor.description = [
        ('TEAMID',), ('YEAR',), ('SPRINT',), ('STARTDATE',),
        ('ENDDATE',), ('WAVE',), ('UNIT',), ('CAPACITY',),
        ('COMPLETE',), ('MAINTENANCE',), ('BUG',), ('CODINGTASK',),
        ('AICODINGTASK',), ('TDDTASK',), ('SPRINTCOMMENT',), ('ANALYSIS',)
    ]
    cursor.fetchall.return_value = [
        ('note', '2018', '', '20180706', '20180819', 'W6', 'HR', '726',
         '0', '92', '92.0', 26, 3, 10, '', '0')
    ]
    return cursor


class TestMetadataEndpoint:
    """Test the OData metadata endpoint"""
    
    def test_metadata_endpoint_exists(self, client):
        """AC4: The metadata endpoint is accessible"""
        response = client.get('/odata/ai_srv/$metadata')
        assert response.status_code == 200
    
    def test_metadata_content_type(self, client):
        """Metadata should return XML content type"""
        response = client.get('/odata/ai_srv/$metadata')
        assert 'application/xml' in response.content_type or 'text/xml' in response.content_type
    
    def test_metadata_contains_entity_type(self, client):
        """Metadata should contain AI_CODING_RATE entity definition"""
        response = client.get('/odata/ai_srv/$metadata')
        assert b'AI_CODING_RATE' in response.data
        assert b'EntityType' in response.data


class TestServiceEndpoint:
    """Test the main OData service endpoint"""
    
    def test_service_endpoint_exists(self, client):
        """AC3: The service endpoint path is /odata/ai_srv/AI_CODING_RATE"""
        with patch('app.service.get_db_connection') as mock_conn:
            mock_cursor = MagicMock()
            mock_cursor.description = [('TEAMID',)]
            mock_cursor.fetchall.return_value = []
            mock_conn.return_value.cursor.return_value = mock_cursor
            
            response = client.get('/odata/ai_srv/AI_CODING_RATE')
            assert response.status_code == 200
    
    def test_service_returns_json(self, client):
        """Service should return JSON response"""
        with patch('app.service.get_db_connection') as mock_conn:
            mock_cursor = MagicMock()
            mock_cursor.description = [('TEAMID',)]
            mock_cursor.fetchall.return_value = []
            mock_conn.return_value.cursor.return_value = mock_cursor
            
            response = client.get('/odata/ai_srv/AI_CODING_RATE')
            assert 'application/json' in response.content_type
    
    @patch('app.service.get_db_connection')
    def test_service_returns_odata_structure(self, mock_conn, client, mock_db_cursor):
        """AC2: The service follows the OData protocol"""
        mock_conn.return_value.cursor.return_value = mock_db_cursor
        
        response = client.get('/odata/ai_srv/AI_CODING_RATE')
        data = json.loads(response.data)
        
        assert 'd' in data
        assert 'results' in data['d']
    
    @patch('app.service.get_db_connection')
    def test_response_property_names_match_exactly(self, mock_conn, client, mock_db_cursor):
        """AC7: The response property names match the provided example exactly"""
        mock_conn.return_value.cursor.return_value = mock_db_cursor
        
        response = client.get('/odata/ai_srv/AI_CODING_RATE')
        data = json.loads(response.data)
        
        if data['d']['results']:
            result = data['d']['results'][0]
            # Check exact property names (not uppercase)
            assert 'TeamId' in result
            assert 'Year' in result
            assert 'Sprint' in result
            assert 'Wave' in result
            assert 'StartDate' in result
            assert 'EndDate' in result
            assert 'Unit' in result
            assert 'Capacity' in result
            assert 'Complete' in result
            assert 'Maintenance' in result
            assert 'Bug' in result
            assert 'CodingTask' in result
            assert 'AICodingTask' in result
            assert 'TDDTask' in result
            assert 'SprintComment' in result
            assert 'Analysis' in result
            
            # Property names should NOT be all uppercase
            assert 'TEAMID' not in result
            assert 'YEAR' not in result
    
    @patch('app.service.get_db_connection')
    def test_response_contains_metadata(self, mock_conn, client, mock_db_cursor):
        """Each result should contain __metadata"""
        mock_conn.return_value.cursor.return_value = mock_db_cursor
        
        response = client.get('/odata/ai_srv/AI_CODING_RATE')
        data = json.loads(response.data)
        
        if data['d']['results']:
            result = data['d']['results'][0]
            assert '__metadata' in result
            assert 'id' in result['__metadata']
            assert 'uri' in result['__metadata']
            assert 'type' in result['__metadata']


class TestFiltering:
    """Test filtering capabilities"""
    
    @patch('app.service.get_db_connection')
    def test_filter_by_teamid(self, mock_conn, client, mock_db_cursor):
        """AC6: The service supports filtering by TeamId"""
        mock_conn.return_value.cursor.return_value = mock_db_cursor
        
        response = client.get('/odata/ai_srv/AI_CODING_RATE?$filter=TeamId eq \'note\'')
        assert response.status_code == 200
        
        # Verify the SQL query was called with TeamId filter
        mock_cursor = mock_conn.return_value.cursor.return_value
        execute_call = mock_cursor.execute.call_args
        assert 'TEAMID' in execute_call[0][0].upper()
    
    @patch('app.service.get_db_connection')
    def test_filter_by_year(self, mock_conn, client, mock_db_cursor):
        """AC6: The service supports filtering by Year"""
        mock_conn.return_value.cursor.return_value = mock_db_cursor
        
        response = client.get('/odata/ai_srv/AI_CODING_RATE?$filter=Year eq \'2018\'')
        assert response.status_code == 200
        
        mock_cursor = mock_conn.return_value.cursor.return_value
        execute_call = mock_cursor.execute.call_args
        assert 'YEAR' in execute_call[0][0].upper()
    
    @patch('app.service.get_db_connection')
    def test_filter_by_sprint(self, mock_conn, client, mock_db_cursor):
        """AC6: The service supports filtering by Sprint"""
        mock_conn.return_value.cursor.return_value = mock_db_cursor
        
        response = client.get('/odata/ai_srv/AI_CODING_RATE?$filter=Sprint eq \'S1\'')
        assert response.status_code == 200
        
        mock_cursor = mock_conn.return_value.cursor.return_value
        execute_call = mock_cursor.execute.call_args
        assert 'SPRINT' in execute_call[0][0].upper()
    
    @patch('app.service.get_db_connection')
    def test_filter_by_wave(self, mock_conn, client, mock_db_cursor):
        """AC6: The service supports filtering by Wave"""
        mock_conn.return_value.cursor.return_value = mock_db_cursor
        
        response = client.get('/odata/ai_srv/AI_CODING_RATE?$filter=Wave eq \'W6\'')
        assert response.status_code == 200
        
        mock_cursor = mock_conn.return_value.cursor.return_value
        execute_call = mock_cursor.execute.call_args
        assert 'WAVE' in execute_call[0][0].upper()
    
    @patch('app.service.get_db_connection')
    def test_multiple_filters(self, mock_conn, client, mock_db_cursor):
        """Service should support multiple filters combined with 'and'"""
        mock_conn.return_value.cursor.return_value = mock_db_cursor
        
        response = client.get('/odata/ai_srv/AI_CODING_RATE?$filter=TeamId eq \'note\' and Year eq \'2018\'')
        assert response.status_code == 200
        
        mock_cursor = mock_conn.return_value.cursor.return_value
        execute_call = mock_cursor.execute.call_args
        sql = execute_call[0][0].upper()
        assert 'TEAMID' in sql
        assert 'YEAR' in sql
        assert 'AND' in sql


class TestDatabaseConnection:
    """Test database connection logic"""
    
    @patch('app.service.os.getenv')
    @patch('app.service.dbapi.connect')
    def test_db_connection_uses_env_variables(self, mock_connect, mock_getenv):
        """AC5: The service reads HANA DB connection parameters from .env"""
        mock_getenv.side_effect = lambda key, default=None: {
            'HANA_HOST': 'test-host.hana.ondemand.com',
            'HANA_PORT': '443',
            'HANA_USER': 'test_user',
            'HANA_PASSWORD': 'test_pass',
            'HANA_ENCRYPT': 'true'
        }.get(key, default)
        
        get_db_connection()
        
        # Verify connection was attempted with correct parameters
        mock_connect.assert_called_once()
        call_kwargs = mock_connect.call_args[1]
        assert call_kwargs['address'] == 'test-host.hana.ondemand.com'
        assert call_kwargs['port'] == 443
        assert call_kwargs['user'] == 'test_user'
        assert call_kwargs['password'] == 'test_pass'
