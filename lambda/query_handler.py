import json
import boto3
import time

def lambda_handler(event, context):
    client = boto3.client('athena')
    
    # --- CONFIGURATION ---
    # Database name you created in Glue
    DATABASE = 'green_pulse_db'
    # Table name created by the Crawler (CHECK THIS in Athena Console!)
    TABLE = 'green_pulse_raw_data_your_name'  
    # Bucket to store query results (Created in Phase 1)
    OUTPUT_BUCKET = 's3://green-pulse-athena-results-[your-name]/'
    # ---------------------

    # 1. Get parameters from API Gateway
    query_params = event.get('queryStringParameters') or {}
    query_type = query_params.get('type', 'peak_load')
    year_input = query_params.get('year', '2017')
    
    # 2. Select the SQL Query (Using Glue lowercase column names)
    if query_type == 'peak_load':
        query_string = f"""
            SELECT substr(datetime, 6, 2) as label, MAX(aep_mw) as value 
            FROM "{DATABASE}"."{TABLE}" 
            WHERE substr(datetime, 1, 4) = '{year_input}' 
            GROUP BY substr(datetime, 6, 2) 
            ORDER BY label
        """
    elif query_type == 'hourly_avg':
        query_string = f"""
            SELECT substr(datetime, 12, 2) as label, AVG(aep_mw) as value 
            FROM "{DATABASE}"."{TABLE}" 
            GROUP BY substr(datetime, 12, 2) 
            ORDER BY label
        """
    elif query_type == 'top_5_days':
        query_string = f"""
            SELECT substr(datetime, 1, 10) as label, SUM(aep_mw) as value 
            FROM "{DATABASE}"."{TABLE}" 
            GROUP BY substr(datetime, 1, 10) 
            ORDER BY value DESC 
            LIMIT 5
        """
    else:
        return {'statusCode': 400, 'body': json.dumps('Invalid query type')}

    # 3. Start Query Execution
    try:
        response = client.start_query_execution(
            QueryString=query_string,
            QueryExecutionContext={'Database': DATABASE},
            ResultConfiguration={'OutputLocation': OUTPUT_BUCKET}
        )
        query_execution_id = response['QueryExecutionId']
        
        # 4. Wait for Query to Complete
        status = 'RUNNING'
        while status in ['RUNNING', 'QUEUED']:
            time.sleep(1)
            response = client.get_query_execution(QueryExecutionId=query_execution_id)
            status = response['QueryExecution']['Status']['State']
            
        if status != 'SUCCEEDED':
            return {'statusCode': 500, 'body': json.dumps(f"Query Failed: {status}")}

        # 5. Fetch Results
        results = client.get_query_results(QueryExecutionId=query_execution_id)
        
        # 6. Parse results (Skip header row)
        rows = results['ResultSet']['Rows']
        parsed_data = []
        for row in rows[1:]:
            # Athena returns data as strings, handle potential missing values
            label = row['Data'][0].get('VarCharValue', '')
            value = row['Data'][1].get('VarCharValue', '0')
            parsed_data.append({'label': label, 'value': value})

        return {
            'statusCode': 200,
            'headers': {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "Content-Type",
                "Access-Control-Allow-Methods": "OPTIONS,GET"
            },
            'body': json.dumps(parsed_data)
        }

    except Exception as e:
        return {'statusCode': 500, 'body': json.dumps(str(e))}