import pytube
from pytube import YouTube
import re

def clean_youtube_url(url):
    """Clean YouTube URL from playlist, watch parameters, etc."""
    # Remove everything after & if present
    url = url.split('&')[0]
    
    # Extract video ID
    patterns = [
        r'(?:v=|/)([0-9A-Za-z_-]{11}).*',
        r'(?:embed/)([0-9A-Za-z_-]{11})',
        r'(?:youtu\.be/)([0-9A-Za-z_-]{11})'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            video_id = match.group(1)
            return f"https://www.youtube.com/watch?v={video_id}"
    
    return url

def download_youtube_video():
    link = input("Enter the link of the video: ").strip()
    
    if not link:
        print("No link provided!")
        return
    
    # Clean the link
    clean_link = clean_youtube_url(link)
    print(f"Processing: {clean_link}")
    
    try:
        # Try with multiple approaches
        yt = YouTube(
            clean_link,
            use_oauth=True,
            allow_oauth_cache=True,
            # Add these for better compatibility
            on_progress_callback=None,
            on_complete_callback=None
        )
        
        print(f"Title: {yt.title}")
        print(f"Duration: {yt.length} seconds")
        print(f"Author: {yt.author}")
        
        # Try different stream selection methods
        streams = yt.streams
        
        # Method 1: Get highest resolution progressive
        stream = streams.filter(
            progressive=True,
            file_extension="mp4"
        ).order_by("resolution").desc().first()
        
        # Method 2: If no progressive, get adaptive and merge
        if not stream:
            print("No progressive stream found, trying adaptive...")
            video_stream = streams.filter(
                type="video",
                file_extension="mp4"
            ).order_by("resolution").desc().first()
            
            audio_stream = streams.filter(
                type="audio",
                file_extension="mp4"
            ).order_by("abr").desc().first()
            
            if video_stream and audio_stream:
                print("Downloading video and audio separately...")
                video_stream.download(filename="video_temp")
                audio_stream.download(filename="audio_temp")
                # Note: You'll need ffmpeg to merge them
                print("Download complete. Use ffmpeg to merge video_temp.mp4 and audio_temp.mp4")
                return
            else:
                raise RuntimeError("No suitable streams found")
        
        # Download with progress
        print(f"Downloading: {stream.resolution} ({stream.filesize_mb:.1f} MB)...")
        stream.download()
        
        print(f"\n✅ Video downloaded successfully: {yt.title}")
        
    except pytube.exceptions.PytubeError as e:
        print(f"Pytube error: {e}")
        print("Try updating pytube: pip install --upgrade pytube")
    except Exception as e:
        print(f"Unexpected error: {e}")
        print("\nTroubleshooting tips:")
        print("1. Update pytube: pip install --upgrade pytube")
        print("2. Try a different video URL")
        print("3. Check your internet connection")
        print("4. YouTube might have changed their API")

if __name__ == "__main__":
    download_youtube_video()