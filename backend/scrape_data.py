from pathlib import Path
from googleapiclient.errors import HttpError
import re
from urllib.parse import urlparse, parse_qs
from dotenv import load_dotenv
import os
from googleapiclient.discovery import build
import json
from pandas import json_normalize

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
DATA_DIR = PROJECT_DIR / "data"

load_dotenv(PROJECT_DIR / ".env")

API_KEY = os.environ.get("YOUTUBE_API_KEY")


def get_youtube_client():
    api_key = os.environ.get("YOUTUBE_API_KEY")
    if not api_key:
        raise RuntimeError("YOUTUBE_API_KEY is not configured")
    return build("youtube", "v3", developerKey=api_key)


def extract_video_id(url: str) -> str:
    """
    Extracts the YouTube video ID from common URL formats.
    """

    parsed = urlparse(url.strip())

    # https://youtu.be/VIDEO_ID
    if parsed.netloc == "youtu.be":
        return parsed.path.lstrip("/")

    # https://www.youtube.com/watch?v=VIDEO_ID
    if "youtube.com" in parsed.netloc:
        query = parse_qs(parsed.query)
        if "v" in query:
            return query["v"][0]

    # fallback regex
    match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11})", url)
    if match:
        return match.group(1)

    raise ValueError("Could not extract video ID.")


def download_video_metadata(video_url):
    """Downloads Video Information from the youtube api and stores it in data/videos as Json"""
    video_id = extract_video_id(video_url)
    request = get_youtube_client().videos().list(
        part="snippet,statistics",
        id=video_id
    )

    response = request.execute()

    if not response["items"]:
        return None

    item = response["items"][0]

    snippet = item["snippet"]
    statistics = item.get("statistics", {})

    video_path = DATA_DIR / "videos" / f"video_{video_id}.json"
    video_path.parent.mkdir(parents=True, exist_ok=True)
    with open(video_path, "w", encoding="utf-8") as fp:
        json.dump(obj={
            "video_id": video_id,
            "title": snippet.get("title"),
            "description": snippet.get("description"),
            "tags": snippet.get("tags", []),
            "category_id": snippet.get("categoryId"),
            "channel_id": snippet.get("channelId"),
            "channel_title": snippet.get("channelTitle"),
            "published_at": snippet.get("publishedAt"),
            "default_language": snippet.get("defaultLanguage"),
            "default_audio_language": snippet.get("defaultAudioLanguage"),
            "view_count": statistics.get("viewCount"),
            "like_count": statistics.get("likeCount"),
            "comment_count": statistics.get("commentCount"),
        },
            fp=fp,
            ensure_ascii=False, indent=4)


def get_video_metadata(video_url: str):
    """Reads the youtube video metadata stored at data/videos as json and returns DataFrame of it"""
    video_id = extract_video_id(video_url)
    path = DATA_DIR / "videos" / f"video_{video_id}.json"
    if not path.exists():
        raise FileNotFoundError(
            f"No comment data found for video id {video_id}")

    with open(path, "r", encoding="utf-8") as fp:
        result = json.load(fp)

    df = json_normalize(result)
    df.columns = [col.split(".")[-1] for col in df.columns]
    df = df[
        [
            "title",
            "description",
            "tags",
            "published_at",
            "default_language",
            "default_audio_language",
            "view_count",
            "like_count",
            "comment_count"
        ]
    ]

    return df


def download_comment_threads(video_url: str, max_comments: int = 10):
    """Download at most max_comments number of comments and store it in data/comments as Json"""
    video_id = extract_video_id(video_url)

    comments = []
    page_size = min(max_comments, 100)

    youtube_client = get_youtube_client()
    request = youtube_client.commentThreads().list(
        part="snippet",
        videoId=video_id,
        maxResults=page_size,
        textFormat="plainText",
        order="relevance",
        fields="""
                items(
                    snippet(
                        totalReplyCount,
                        topLevelComment(
                            id,
                            snippet(
                                authorDisplayName,
                                textOriginal,
                                likeCount,
                                publishedAt,
                                updatedAt
                            )
                        )
                    )
                ),
                nextPageToken
""".replace("\n", "").replace(" ", "")
    )

    try:
        while request and len(comments) < max_comments:
            response = request.execute()
            comments.extend(response["items"])

            if len(comments) >= max_comments:
                comments = comments[:max_comments]
                break

            request = youtube_client.commentThreads().list_next(request, response)

        comments_path = DATA_DIR / "comments" / f"comments_{video_id}.json"
        comments_path.parent.mkdir(parents=True, exist_ok=True)

        with open(comments_path, "w", encoding="utf-8") as f:
            json.dump(comments, f, ensure_ascii=False, indent=4)

        return comments

    except HttpError as e:
        print(f"YouTube API error: {e}")
        return []


def get_comments(video_url: str):
    """Read all the comments stored it in data/comments and return DataFrame of it"""
    video_id = extract_video_id(video_url)
    path = DATA_DIR / "comments" / f"comments_{video_id}.json"
    if not path.exists():
        raise FileNotFoundError(
            f"No comment data found for video id {video_id}")

    with open(path, "r", encoding="utf-8") as fp:
        result = json.load(fp)

    df = json_normalize(result)
    df.columns = [col.split(".")[-1] for col in df.columns]
    df = df[
        ["id",
            "authorDisplayName",
            "textOriginal",
            "likeCount",
            "publishedAt",
            "updatedAt",
            "totalReplyCount",
         ]
    ]
    # return df
    return df.drop_duplicates(subset='id')


if __name__ == "__main__":

    url = input("YouTube URL: ")
    download_comment_threads(url, max_comments=50)
    print(get_comments(url).to_markdown)
