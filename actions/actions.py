# This files contains your custom actions which can be used to run
# custom Python code.
#
# See this guide on how to implement these action:
# https://rasa.com/docs/rasa/custom-actions


# This is a simple example for a custom action which utters "Hello World!"

# from typing import Any, Text, Dict, List
#
# from rasa_sdk import Action, Tracker
# from rasa_sdk.executor import CollectingDispatcher
#
#
# class ActionHelloWorld(Action):
#
#     def name(self) -> Text:
#         return "action_hello_world"
#
#     def run(self, dispatcher: CollectingDispatcher,
#             tracker: Tracker,
#             domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
#
#         dispatcher.utter_message(text="Hello World!")
#
#         return []
from typing import Any, Text, Dict, List,  Tuple, Optional
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet
import mysql.connector  # Assuming MySQL, adjust based on your DB

# Database connection configuration
DB_CONFIG = {
    'user': 'root',
    'password': 'abhi77',
    'host': 'localhost',
    'database': 'chatbot1',
}

def convert_to_fiscal_year(year: int) -> str:
    return f"{year}-{str(year + 1)[-2:]}"  # Produces the format "2023-24"

def fetch_water_level(year: Optional[Text] = None, state: Optional[Text] = None, district: Optional[Text] = None) -> List[Tuple]:
    """Fetches the groundwater level based on the year, state, and district."""
    try:
        # Establish a connection to the database
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()

        # Convert the year to fiscal year format
        fiscal_year = convert_to_fiscal_year(int(year)) if year else None

        # Construct the SQL query based on the available parameters
        query = "SELECT * FROM pre_monsoon_water_levels_post_monsoon_water_levels_1725084720257 WHERE 1=1 "
        params = []

        if year:
            query += " AND Year = %s"
            params.append(fiscal_year)

        if state:
            query += " AND State = %s"
            params.append(state)

        if district:
            query += " AND District = %s"
            params.append(district)
        query+= "ORDER BY District, State, Year"
        cursor.execute(query, params)

        results = cursor.fetchall()

        # Return the water levels if found
        if results:
            return  results
        else:
            return []
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return []
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

class ActionFetchGroundwaterLevelByYearAndState(Action):

    def name(self) -> Text:
        return "action_fetch_groundwater_level_by_year_and_state"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        year = tracker.get_slot('year')
        state = tracker.get_slot('state')

        if year and state:
            water_level = fetch_water_level(year, state=state)

            if water_level:
                table_message = "Year\t|\tDistrict\t|\tState\t|\tWater Level<br>"
                table_rows = ''
                for row in water_level:
                    table_rows+= (f"{row[0]} | {row[1]} | {row[2]} | {row[3]}<br>")

                table_message+=table_rows
                dispatcher.utter_message(text=f"The groundwater levels in {state} for {year} are:<br>{table_message}")
            elif (water_level == ""):
                dispatcher.utter_message(text=f"Sorry, I couldn't find groundwater level data for {state} in {convert_to_fiscal_year(int(year))}.")
        else:
            dispatcher.utter_message(text="Please provide a year and state to fetch the groundwater level.")
        
        return []

class ActionFetchGroundwaterLevelByYearAndDistrict(Action):

    def name(self) -> Text:
        return "action_fetch_groundwater_level_by_year_and_district"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        year = tracker.get_slot('year')
        district = tracker.get_slot('district')

        if year and district:
            water_level = fetch_water_level(year, district=district)

            if water_level:
                table_message = "Year\t|\tDistrict\t|\tState\t|\tWater Level<br>"
                table_rows = ''
                for row in water_level:
                    table_rows+= (f"{row[0]} | {row[1]} | {row[2]} | {row[3]}<br>")

                table_message+=table_rows
                dispatcher.utter_message(text=f"The groundwater levels  in {district} for {year} are:<br>{table_message}")
            elif (water_level == ""):
                dispatcher.utter_message(text=f"Sorry, I couldn't find groundwater level data for {district} in {convert_to_fiscal_year(int(year))}.")
        else:
            dispatcher.utter_message(text="Please provide a year and district to fetch the groundwater level.")
        
        return []

class ActionFetchGroundwaterLevelByYearStateAndDistrict(Action):

    def name(self) -> Text:
        return "action_fetch_groundwater_level_by_year_state_and_district"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        year = tracker.get_slot('year')
        state = tracker.get_slot('state')
        district = tracker.get_slot('district')

        if year and state and district:
            water_level = fetch_water_level(year, state=state, district=district)

            if water_level:
                table_message = "Year\t|\tDistrict\t|\tState\t|\tWater Level"
                table_rows = ''
                for row in water_level:
                    table_rows+= (f"<br>{row[0]} | {row[1]} | {row[2]} | {row[3]}")

                table_message+=table_rows
                dispatcher.utter_message(text=f"The groundwater levels in {district}, {state} in for {year} are:<br>{table_message}")
            elif (water_level == ""):
                dispatcher.utter_message(text=f"Sorry, I couldn't find groundwater level data for {district}, {state} in {convert_to_fiscal_year(int(year))}.")
        else:
            dispatcher.utter_message(text="Please provide a year, state, and district to fetch the groundwater level.")
        
        return []
    
def extract_quoted_string(s):
    # Initialize variables to store the results
    in_single_quotes = False
    in_double_quotes = False
    extracted_string = ''
    current_quote = None
    found_quote = False

    # Iterate over each character in the string
    for char in s:
        if char == "'":
            if in_single_quotes:
                # Closing single quote found
                in_single_quotes = False
                found_quote = True
            else:
                # Opening single quote found
                if in_double_quotes:
                    # Nested quotes are not allowed
                    return None
                in_single_quotes = True
                current_quote = "'"
                found_quote = True
        elif char == '"':
            if in_double_quotes:
                # Closing double quote found
                in_double_quotes = False
                found_quote = True
            else:
                # Opening double quote found
                if in_single_quotes:
                    # Nested quotes are not allowed
                    return None
                in_double_quotes = True
                current_quote = '"'
                found_quote = True
        else:
            # Append characters to the extracted string if within quotes
            if in_single_quotes or in_double_quotes:
                extracted_string += char

    # Check if the quotes are properly closed
    if (in_single_quotes or in_double_quotes):
        return None

    # Remove surrounding quotes if present
    if extracted_string.startswith("'") and extracted_string.endswith("'"):
        extracted_string = extracted_string[1:-1]
    elif extracted_string.startswith('"') and extracted_string.endswith('"'):
        extracted_string = extracted_string[1:-1]

    # Return None if no quotes were found
    if not found_quote:
        return None

    return extracted_string

# Fetch Description of terms 

class ActionQueryTerm(Action):
    def name(self) -> Text:
        return "action_query_term"
    
    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        term = tracker.get_slot('term')
        line = tracker.latest_message.get('text', '').strip()
        result = extract_quoted_string(line)
        if result is not None:
            term = extract_quoted_string(line)
        if term:
            term = term.strip()  # Remove any leading/trailing whitespace
            if term.lower() == 'groundwater':
                dispatcher.utter_message(text="""Groundwater is water that exists beneath the Earth's surface in saturated zones called aquifers. These zones are filled with water from rainfall and other sources.""")
                dispatcher.utter_message(response="utter_definition")
            else:
                try:
                    connection = mysql.connector.connect(**DB_CONFIG)
                    cursor = connection.cursor()
                    query = "SELECT * FROM hydrological_terminology_1 WHERE Term LIKE %s"
                    cursor.execute(query, (f"{term}",))
                    
                    result = cursor.fetchall()

                    if result:
                        table_message= f"{term} is defined as:<br>"
                        for row in result:
                            table_message+=f" \t{row[1]}<br>"
                        dispatcher.utter_message(text=f"{table_message}<br>Use quotes for Multi-Word term<br>")
                    else:
                        dispatcher.utter_message(text=f"Sorry, I couldn't find the definition of '{term}'. Please check the spelling again or Use quotes for Multi-Word term")
                except mysql.connector.Error as err:
                    dispatcher.utter_message(text=f"Database error: {err}")
                finally:
                    cursor.close()
                    connection.close()
        else:
            dispatcher.utter_message(text="Please provide a term to know its definition. Use quotes for Multi-Word term")
        
        return []

# Fallback action to handle unrecognized queries
class ActionDefaultFallback(Action):

    def name(self) -> Text:
        return "action_default_fallback"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        dispatcher.utter_message(text="I'm sorry, I didn't understand that. Could you please rephrase?")
        return []
