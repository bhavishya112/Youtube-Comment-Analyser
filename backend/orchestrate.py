import pickle
from pathlib import Path
from backend.scrape_data import get_comments, download_comment_threads, get_video_metadata, download_video_metadata, extract_video_id
from backend.process_data import build_dashboard_data
import uuid
from threading import Thread

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
DATA_DIR = PROJECT_DIR / "data"
VARIABLES_PATH = BASE_DIR / "variables_state.pkl"

STATUS = {}  # structure= {job_id : {"status" : "--","stage":"---"}}
VARIABLES = {}  # structure= {job_id : variables}


def start_analysis(video_url: str) -> str:
    """Start analysis in a background thread and return its job ID."""
    job_id = str(uuid.uuid4())
    STATUS[job_id] = {
        "state": "running",
        "stage": "analysing..."
    }
    Thread(
        target=gather_data,
        args=(job_id, STATUS[job_id], video_url),
        daemon=True,
    ).start()
    return job_id


# status = {"stage":"---","state":"---"}
def gather_data(job_id: str, status: dict, youtube_url: str):
    try:
        """Does all the Download-Read-PreProcess Logic, Performance Main Orchestration Logic. 
        Stores the calculated and processed variables inside variables_state.pkl because at refresh the dashboard lost its data

        Args:
            job_id (str): job_id of the server
            status (dict): the internal status variable for updating frontend about inner processes (see STATUS)
            youtube_url (str): youtube's video_url to start gathering the comments
        """
        from backend.topic_clustering import cluster_comments

        video_id = extract_video_id(youtube_url)
        if not (DATA_DIR / "comments" / f"comments_{video_id}.json").exists():
            status['stage'] = 'downloading comments'
            download_comment_threads(youtube_url, max_comments=200)

        if not (DATA_DIR / "videos" / f"video_{video_id}.json").exists():
            status['stage'] = 'downloading video metadata'
            download_video_metadata(youtube_url)

        status['stage'] = 'retrieving data'
        df_video = get_video_metadata(youtube_url)
        df_comments = get_comments(youtube_url)

        docs = df_comments["textOriginal"].tolist()

        status['stage'] = 'clustering comments'
        topic_model, topics, probs = cluster_comments(docs)

        status['stage'] = 'preparing dashboard variables'
        variables = build_dashboard_data(video_df=df_video, comments_df=df_comments,
                                         topics=topics, topic_model=topic_model, probabilities=probs)

        status['stage'] = 'storing variables'
        with open(VARIABLES_PATH, "wb") as fb:
            pickle.dump(variables, fb)

        # return variables
        VARIABLES[job_id] = {"variables": variables}

        status['state'] = 'complete'
    except Exception as E:
        import logging
        logging.exception("Analysis job %s failed", job_id)
        status["error"] = str(E)
        status['state'] = 'failed'

# def gather_data(job_id: str, youtube_url: str): #dummy gather_data
#     with open(VARIABLES_PATH, "rb") as fb:
#         variables = pickle.load(fb)

#     STATUS[job_id]["stage"] = "orchestrating"

#     time.sleep(0.5)

#     STATUS[job_id]["stage"] = "paraphrasing"

#     time.sleep(0.5)

#     STATUS[job_id]["stage"] = "writing"

#     time.sleep(0.5)

#     STATUS[job_id]["status"] = "complete"
#     # return variables
#     VARIABLES[job_id] = {"variables": variables}


def get_analysis_status(job_id: str) -> dict:
    """Updates the client on current running internal processes
    Args:
        job_id (str): Job Id of the process in the server
    Returns:
        status (dict): status of the form {"state":"running","stage":"downloading data"}"""
    return STATUS[job_id]


def get_analysis_result(job_id: str) -> dict:
    """Returns the Final Calculated Dashboard Variables(Currently Useless as we're directly saving things in pickle file)
    Args:
        job_id (str): Job ID of the Thread running on the Agent Server
    Returns:
        variables (dict): dictionary of all calculated and preprocessed variables
        """
    return VARIABLES[job_id]["variables"]
