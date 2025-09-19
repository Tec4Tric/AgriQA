import os
import json
import openai

# Set your OpenAI API key
openai.api_key = api_key

def load_abstract_from_json(file_path):
    """
    Load the abstract from a JSON file.
    """
    with open(file_path, 'r') as f:
        data = json.load(f)
    return data


def generate_questions(abstract, question_type, num_questions=5):
    """
    Generate specific types of questions from the abstract.
    """
    prompt_templates = {
        "single-hop": f"""
        Generate upto {num_questions} single-hop questions based on the abstract. These should be simple, direct, and answerable using one part of the paper. Just return the questions without numbering.
        Abstract:
        {abstract}
        """,
        "multi-hop": f"""
        Generate upto {num_questions} multi-hop questions based on the abstract. These questions should require combining information from multiple parts of the paper. Just return the questions without numbering.
        Abstract:
        {abstract}
        """,
        "deep-analysis": f"""
        Generate upto {num_questions} deep-analysis questions based on the abstract. These questions should require understanding the findings and implications across the entire paper. Just return the questions without numbering.
        Abstract:
        {abstract}
        """,
        "knowledge-intensive": f"""
        Generate upto {num_questions} knowledge-intensive questions based on the abstract. These questions should require domain expertise or external knowledge to answer. Just return the questions without numbering.
        Abstract:
        {abstract}
        """
    }
    prompt = prompt_templates.get(question_type)
    if not prompt:
        raise ValueError(
            "Invalid question type. Choose from: single-hop, multi-hop, deep-analysis, knowledge-intensive.")

    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role": "system",
                         "content": "You are a helpful assistant for building a agricultural domain specific question answering dataset."},
                  {"role": "user", "content": prompt}],
        max_tokens=5000
    )
    questions = response['choices'][0]['message']['content'].split("\n")
    return [q.strip() for q in questions if q.strip()]


def generate_all_questions(abstract, question_types, num_questions=5):
    """
    Generate questions of all specified types from the abstract.
    """
    all_questions = {}
    for q_type in question_types:
        questions = generate_questions(abstract, q_type, num_questions)
        all_questions[q_type] = questions
    return all_questions


def save_questions_to_single_json(abstract, all_questions, paper_id, output_file):
    """
    Save abstract and all questions into a single JSON file.
    """
    data = {
        # "title": title,
        "paper_id": paper_id,
        "abstract": abstract,
        "questions": all_questions
    }
    with open(output_file, 'a') as f:
        json.dump(data, f, indent=4)


def process_multiple_files(file_name, output_dir, question_types, num_questions=5):
    """
    Process multiple JSON files to generate QA datasets.
    Args:
        input_dir (str): Directory containing input JSON files with abstracts.
        output_dir (str): Directory to save the output JSON files.
        question_types (list): List of question types to generate.
        num_questions (int): Number of questions per type.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # for file_name in os.listdir(input_dir):
    if file_name.endswith(".json"):
        # input_path = os.path.join(input_dir, file_name)
        paper_data = load_abstract_from_json(file_name)

        for data in range(len(paper_data)):
            all_questions = {}
            # title = paper_data[data].get("title", "")
            abstract = paper_data[data].get("abstract", "")
            paper_id = paper_data[data].get("paper_id", "unknown")

            # Generate questions of all types
            question_types = ["single-hop", "multi-hop", "deep-analysis", "knowledge-intensive"]

            for q_type in question_types:
                print(f"Generating {q_type} questions for Paper ID: {paper_id}...")
                questions = generate_questions(abstract, q_type, num_questions=5)
                all_questions[q_type] = questions

        # abstract = paper_data.get("abstract", "")
        # paper_id = paper_data.get("paper_id", os.path.splitext(file_name)[0])



            # Generate questions for the paper
            all_questions = generate_all_questions(abstract, question_types, num_questions)

            # Save questions to an output file
            output_file = os.path.join(output_dir, f"{paper_id}_qa_dataset.json")
            save_questions_to_single_json(abstract, all_questions, paper_id, output_file)

            print(f"Questions for Paper ID {paper_id} saved to {output_file}")



    # Example usage
if __name__ == "__main__":

    input_dir = "Directory containing input JSON files"
    output_dir = "Directory to save output files"
    question_types = ["single-hop", "multi-hop", "deep-analysis", "knowledge-intensive"]
    process_multiple_files(input_dir, output_dir, question_types, num_questions=5)
