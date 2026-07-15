import io
import pandas as pd
from django.utils.text import slugify
from questions.models import Category, Question

def import_questions_from_file(file_obj, filename):
    """
    Reads a CSV or Excel file, parses it, cleans data, deduplicates,
    and inserts it into the SQLite database.
    """
    stats = {
        'success': False,
        'total': 0,
        'added': 0,
        'duplicates': 0,
        'errors': []
    }

    try:
        # Read file into DataFrame
        if filename.endswith('.csv'):
            df = pd.read_csv(file_obj)
        elif filename.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(file_obj)
        else:
            stats['errors'].append("Invalid file format. Only CSV and XLSX/XLS are supported.")
            return stats

        # Normalize column names to lowercase
        df.columns = [col.strip().lower() for col in df.columns]

        # Check required columns
        required_cols = ['question', 'domain']
        missing = [col for col in required_cols if col not in df.columns]
        if missing:
            stats['errors'].append(f"Missing required columns: {', '.join(missing)}")
            return stats

        stats['total'] = len(df)

        # Loop through rows and insert
        for index, row in df.iterrows():
            try:
                question_text = str(row['question']).strip() if pd.notna(row['question']) else ""
                if not question_text:
                    stats['errors'].append(f"Row {index+2}: Empty question text.")
                    continue

                domain_name = str(row['domain']).strip() if pd.notna(row['domain']) else ""
                if not domain_name:
                    stats['errors'].append(f"Row {index+2}: Empty domain.")
                    continue

                # Optional columns
                answer = str(row['answer']).strip() if 'answer' in df.columns and pd.notna(row['answer']) else ""
                
                difficulty = "Medium"
                if 'difficulty' in df.columns and pd.notna(row['difficulty']):
                    diff_val = str(row['difficulty']).strip().capitalize()
                    if diff_val in ['Easy', 'Medium', 'Hard']:
                        difficulty = diff_val

                tags = ""
                if 'tags' in df.columns and pd.notna(row['tags']):
                    tags = str(row['tags']).strip()

                # Get or create category
                domain_slug = slugify(domain_name)
                category, created = Category.objects.get_or_create(
                    slug=domain_slug,
                    defaults={'name': domain_name, 'description': f"Questions about {domain_name}"}
                )

                # Check duplicates in DB
                exists = Question.objects.filter(domain=category, question_text__iexact=question_text).exists()
                if exists:
                    stats['duplicates'] += 1
                    continue

                # Save Question
                Question.objects.create(
                    question_text=question_text,
                    answer=answer,
                    difficulty=difficulty,
                    domain=category,
                    tags=tags,
                    source_website="Bulk Import"
                )
                stats['added'] += 1

            except Exception as e:
                stats['errors'].append(f"Row {index+2}: Error saving question - {str(e)}")

        stats['success'] = True

    except Exception as e:
        stats['errors'].append(f"Error parsing file: {str(e)}")

    return stats
