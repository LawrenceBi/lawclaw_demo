"""
AI_CODING_RATE OData Service
Flask-based OData service for reading AI coding rate data from HANA DB
"""

import os
from flask import Flask, request, jsonify, Response
from dotenv import load_dotenv
from hdbcli import dbapi
import re

# Load environment variables
load_dotenv()

app = Flask(__name__)


def get_db_connection():
    """
    Create and return a HANA DB connection using parameters from .env
    AC5: Reads HANA DB connection parameters from .env file
    """
    host = os.getenv('HANA_HOST')
    port = int(os.getenv('HANA_PORT', 443))
    user = os.getenv('HANA_USER')
    password = os.getenv('HANA_PASSWORD')
    encrypt = os.getenv('HANA_ENCRYPT', 'true').lower() == 'true'
    
    connection = dbapi.connect(
        address=host,
        port=port,
        user=user,
        password=password,
        encrypt=encrypt
    )
    return connection


def parse_odata_filter(filter_string):
    """
    Parse OData $filter query parameter and convert to SQL WHERE clause
    Supports: TeamId, Year, Sprint, Wave
    Example: "TeamId eq 'note' and Year eq '2018'"
    """
    if not filter_string:
        return "", []
    
    # Map OData property names to DB column names
    field_mapping = {
        'TeamId': 'TEAMID',
        'Year': 'YEAR',
        'Sprint': 'SPRINT',
        'Wave': 'WAVE'
    }
    
    conditions = []
    params = []
    
    # Split by 'and' (case insensitive)
    parts = re.split(r'\s+and\s+', filter_string, flags=re.IGNORECASE)
    
    for part in parts:
        part = part.strip()
        # Parse: PropertyName eq 'value'
        match = re.match(r"(\w+)\s+eq\s+'([^']*)'", part, re.IGNORECASE)
        if match:
            property_name = match.group(1)
            value = match.group(2)
            
            if property_name in field_mapping:
                db_column = field_mapping[property_name]
                conditions.append(f"{db_column} = ?")
                params.append(value)
    
    if conditions:
        where_clause = " WHERE " + " AND ".join(conditions)
        return where_clause, params
    
    return "", []


def format_result_to_odata(row, cursor_description, base_url):
    """
    Convert database row to OData format with proper property names
    AC7: Property names match exactly (not uppercase)
    """
    # Map DB columns to OData property names (exact case as required)
    column_mapping = {
        'TEAMID': 'TeamId',
        'YEAR': 'Year',
        'SPRINT': 'Sprint',
        'STARTDATE': 'StartDate',
        'ENDDATE': 'EndDate',
        'WAVE': 'Wave',
        'UNIT': 'Unit',
        'CAPACITY': 'Capacity',
        'COMPLETE': 'Complete',
        'MAINTENANCE': 'Maintenance',
        'BUG': 'Bug',
        'CODINGTASK': 'CodingTask',
        'AICODINGTASK': 'AICodingTask',
        'TDDTASK': 'TDDTask',
        'SPRINTCOMMENT': 'SprintComment',
        'ANALYSIS': 'Analysis'
    }
    
    result = {}
    
    for i, col_desc in enumerate(cursor_description):
        col_name = col_desc[0].upper()
        odata_property = column_mapping.get(col_name, col_name)
        
        value = row[i]
        # Convert None to empty string for consistency
        if value is None:
            value = ""
        # Convert to string for consistency with example
        result[odata_property] = str(value)
    
    # Add OData metadata
    team_id = result.get('TeamId', '')
    year = result.get('Year', '')
    sprint = result.get('Sprint', '')
    wave = result.get('Wave', '')
    
    entity_id = f"AI_CODING_RATE(TeamId='{team_id}',Year='{year}',Sprint='{sprint}',Wave='{wave}')"
    
    result['__metadata'] = {
        'id': f"{base_url}/odata/ai_srv/{entity_id}",
        'uri': f"{base_url}/odata/ai_srv/{entity_id}",
        'type': 'AI_SRV.AI_CODING_RATE'
    }
    
    return result


@app.route('/odata/ai_srv/$metadata', methods=['GET'])
def metadata():
    """
    OData metadata endpoint
    AC4: The metadata endpoint is accessible and returns service metadata
    """
    metadata_xml = '''<?xml version="1.0" encoding="utf-8"?>
<edmx:Edmx Version="1.0" xmlns:edmx="http://schemas.microsoft.com/ado/2007/06/edmx">
  <edmx:DataServices m:DataServiceVersion="2.0" xmlns:m="http://schemas.microsoft.com/ado/2007/08/dataservices/metadata">
    <Schema Namespace="AI_SRV" xmlns="http://schemas.microsoft.com/ado/2008/09/edm">
      <EntityType Name="AI_CODING_RATE">
        <Key>
          <PropertyRef Name="TeamId"/>
          <PropertyRef Name="Year"/>
          <PropertyRef Name="Sprint"/>
          <PropertyRef Name="Wave"/>
        </Key>
        <Property Name="TeamId" Type="Edm.String" Nullable="false"/>
        <Property Name="Year" Type="Edm.String" Nullable="false"/>
        <Property Name="Sprint" Type="Edm.String" Nullable="false"/>
        <Property Name="StartDate" Type="Edm.String"/>
        <Property Name="EndDate" Type="Edm.String"/>
        <Property Name="Wave" Type="Edm.String" Nullable="false"/>
        <Property Name="Unit" Type="Edm.String"/>
        <Property Name="Capacity" Type="Edm.String"/>
        <Property Name="Complete" Type="Edm.String"/>
        <Property Name="Maintenance" Type="Edm.String"/>
        <Property Name="Bug" Type="Edm.String"/>
        <Property Name="CodingTask" Type="Edm.Int32"/>
        <Property Name="AICodingTask" Type="Edm.Int32"/>
        <Property Name="TDDTask" Type="Edm.Int32"/>
        <Property Name="SprintComment" Type="Edm.String"/>
        <Property Name="Analysis" Type="Edm.String"/>
      </EntityType>
      <EntityContainer Name="AI_SRV" m:IsDefaultEntityContainer="true">
        <EntitySet Name="AI_CODING_RATE" EntityType="AI_SRV.AI_CODING_RATE"/>
      </EntityContainer>
    </Schema>
  </edmx:DataServices>
</edmx:Edmx>'''
    
    return Response(metadata_xml, mimetype='application/xml')


@app.route('/odata/ai_srv/AI_CODING_RATE', methods=['GET'])
def get_ai_coding_rate():
    """
    Main OData service endpoint
    AC3: Service endpoint path is /odata/ai_srv/AI_CODING_RATE
    AC6: Supports filtering by TeamId, Year, Sprint, Wave
    """
    try:
        # Get filter parameter
        filter_param = request.args.get('$filter', '')
        
        # Parse filter to SQL WHERE clause
        where_clause, params = parse_odata_filter(filter_param)
        
        # Build SQL query
        schema = os.getenv('HANA_SCHEMA', '')
        table_name = f"{schema}.AI_CODING_RATE" if schema else "AI_CODING_RATE"
        
        sql = f"""
        SELECT 
            TEAMID, YEAR, SPRINT, STARTDATE, ENDDATE, WAVE,
            UNIT, CAPACITY, COMPLETE, MAINTENANCE, BUG,
            CODINGTASK, AICODINGTASK, TDDTASK, SPRINTCOMMENT, ANALYSIS
        FROM {table_name}
        {where_clause}
        """
        
        # Execute query
        connection = get_db_connection()
        cursor = connection.cursor()
        
        if params:
            cursor.execute(sql, params)
        else:
            cursor.execute(sql)
        
        rows = cursor.fetchall()
        
        # Get base URL for metadata links
        base_url = os.getenv('SERVICE_BASE_URL', request.url_root.rstrip('/'))
        
        # Format results
        results = []
        for row in rows:
            formatted_row = format_result_to_odata(row, cursor.description, base_url)
            results.append(formatted_row)
        
        # Close connection
        cursor.close()
        connection.close()
        
        # Return OData response
        # AC2: Follows OData protocol
        response = {
            'd': {
                'results': results
            }
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'InternalError',
                'message': str(e)
            }
        }), 500


@app.route('/odata/ai_srv', methods=['GET'])
def service_document():
    """Service document endpoint"""
    base_url = os.getenv('SERVICE_BASE_URL', request.url_root.rstrip('/'))
    return jsonify({
        'd': {
            'EntitySets': [
                'AI_CODING_RATE'
            ]
        }
    })


if __name__ == '__main__':
    port = int(os.getenv('FLASK_PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
