import io
import zipfile
import requests
import frontmatter

def read_repo_data(repo_owner, repo_name):
    """
    Download and parse all markdown files from a GitHub repository.
    
    Args:
        repo_owner: GitHub username or organization
        repo_name: Repository name
    
    Returns:
        List of dictionaries containing file content and metadata
    """
    
    # GitHub provides a special URL to download repositories as a .zip archive
    prefix = 'https://codeload.github.com' 
    url = f'{prefix}/{repo_owner}/{repo_name}/zip/refs/heads/main'
    
    # Send a GET request to download the repo zip file
    resp = requests.get(url)
    
    # If the download fails (status not 200 OK), stop and raise an error
    if resp.status_code != 200:
        raise Exception(f"Failed to download repository: {resp.status_code}")

    # This will store all processed markdown data (list of dicts)
    repository_data = []
    
    # Open the downloaded zip file directly from memory (no saving to disk needed)
    zf = zipfile.ZipFile(io.BytesIO(resp.content))
    
    # Loop through every file inside the zip archive
    for file_info in zf.infolist():
        filename = file_info.filename  # full path of the file inside the repo
        filename_lower = filename.lower()  # lowercase name for easy extension check

        # Only process markdown files (.md or .mdx), skip everything else
        if not (filename_lower.endswith('.md') 
            or filename_lower.endswith('.mdx')):
            continue
    
        try:
            # Open the markdown file inside the zip
            with zf.open(file_info) as f_in:
                # Read file contents, decode from bytes to text (ignore bad characters)
                content = f_in.read().decode('utf-8', errors='ignore')
                
                # Use frontmatter to parse the file into metadata + content
                post = frontmatter.loads(content)
                
                # Convert everything into a dictionary (metadata + content)
                data = post.to_dict()
                
                # Add the filename (useful for tracing where content came from)
                data['filename'] = filename
                
                # Store this file’s structured data in our list
                repository_data.append(data)
        
        except Exception as e:
            # If something goes wrong with a file, print the error but keep going
            print(f"Error processing {filename}: {e}")
            continue
    
    # Close the zip file when finished
    zf.close()
    
    # Return the full list of parsed documents
    return repository_data


evidently= read_repo_data("evidentlyai", "docs")

print (f"Evidently documents:{len(evidently) }")