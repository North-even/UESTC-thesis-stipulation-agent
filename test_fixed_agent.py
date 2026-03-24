import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_fixed_agent():
    try:
        print("Importing fixed agent...")
        from agent_core_fixed import create_agent
        print("✅ Fixed agent imported successfully")
        
        print("Creating agent...")
        agent = create_agent()
        print("✅ Fixed agent created successfully!")
        
        print("Test completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_fixed_agent()