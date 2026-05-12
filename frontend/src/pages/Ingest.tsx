import { useCallback, useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDropzone } from 'react-dropzone';
import GlassPanel from '../components/GlassPanel';
import { useAppStore } from '../store/useAppStore';
import { predictionAPI, modelAPI } from '../services/api';
import toast from 'react-hot-toast';

export default function Ingest() {
  const navigate = useNavigate();
  const { setImage, setProcessing, modelLoaded, setModelLoaded } = useAppStore();
  const [preview, setPreview] = useState<string | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  useEffect(() => {
    // Check model status on mount
    const checkModelStatus = async () => {
      try {
        const response = await modelAPI.info();
        setModelLoaded(response.data.status === 'loaded');
      } catch (error) {
        console.error('Failed to check model status:', error);
      }
    };
    checkModelStatus();
  }, [setModelLoaded]);

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (file) {
      setSelectedFile(file);
      const reader = new FileReader();
      reader.onload = () => {
        setPreview(reader.result as string);
      };
      reader.readAsDataURL(file);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.tif', '.tiff'],
    },
    maxFiles: 1,
  });

  const handleProcess = async () => {
    if (!selectedFile) {
      toast.error('Please select an image first');
      return;
    }

    if (!modelLoaded) {
      toast.error('Model not loaded. Please load the model first.');
      return;
    }

    try {
      setProcessing({ isProcessing: true, currentStep: 'Segmenting roads...', progress: 0 });
      toast.loading('Processing image...', { id: 'process' });

      const response = await predictionAPI.predict(selectedFile);

      setImage({
        file: selectedFile,
        preview,
        segmentationPath: response.data.results.segmentation_path,
        overlayPath: response.data.results.overlay_path,
        roadPixels: response.data.results.road_pixels,
        roadPercentage: response.data.results.road_percentage,
        imageShape: response.data.results.image_shape,
      });

      toast.success('Image processed successfully', { id: 'process' });
      setProcessing({ isProcessing: false, currentStep: '', progress: 100 });

      navigate('/segment');
    } catch (error: any) {
      console.error('Processing failed:', error);
      toast.error(error.response?.data?.detail || 'Processing failed', { id: 'process' });
      setProcessing({ isProcessing: false, currentStep: '', progress: 0 });
    }
  };

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <GlassPanel className="p-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-headline-md font-headline text-on-surface mb-1">
              Data Ingestion
            </h2>
            <p className="text-body-md text-on-surface-variant">
              Upload satellite imagery for road network extraction
            </p>
          </div>
          <div className="flex items-center gap-2">
            <span className="material-symbols-outlined text-primary-container">
              info
            </span>
            <span className="text-data-sm text-on-surface-variant">
              Supported: PNG, JPG, TIFF
            </span>
          </div>
        </div>
      </GlassPanel>

      <div className="grid grid-cols-2 gap-6">
        {/* Upload Area */}
        <GlassPanel className="p-6">
          <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
            <span className="material-symbols-outlined text-primary-container">
              upload_file
            </span>
            Upload Image
          </h3>

          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-all ${
              isDragActive
                ? 'border-primary-container bg-primary-container/10 glow-cyan'
                : 'border-outline-variant hover:border-primary-container/50 hover:bg-surface-container-high'
            }`}
          >
            <input {...getInputProps()} />
            <span className="material-symbols-outlined text-6xl text-primary-container mb-4 block">
              cloud_upload
            </span>
            {isDragActive ? (
              <p className="text-body-md text-primary-container">
                Drop the image here...
              </p>
            ) : (
              <>
                <p className="text-body-md text-on-surface mb-2">
                  Drag & drop an image here, or click to select
                </p>
                <p className="text-data-sm text-on-surface-variant">
                  Maximum file size: 50MB
                </p>
              </>
            )}
          </div>

          {selectedFile && (
            <div className="mt-4 glass-card p-4 rounded-lg">
              <div className="flex items-center gap-3">
                <span className="material-symbols-outlined text-tertiary-container">
                  check_circle
                </span>
                <div className="flex-1">
                  <p className="text-body-md text-on-surface font-medium">
                    {selectedFile.name}
                  </p>
                  <p className="text-data-sm text-on-surface-variant">
                    {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
                  </p>
                </div>
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    setSelectedFile(null);
                    setPreview(null);
                  }}
                  className="w-8 h-8 rounded-lg bg-error-container/20 hover:bg-error-container/30 transition-colors flex items-center justify-center"
                >
                  <span className="material-symbols-outlined text-error text-sm">
                    close
                  </span>
                </button>
              </div>
            </div>
          )}

          <button
            onClick={handleProcess}
            disabled={!selectedFile || !modelLoaded}
            className="w-full mt-6 px-6 py-4 bg-primary-container text-on-primary rounded-lg font-semibold hover:bg-primary-fixed transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            <span className="material-symbols-outlined">play_arrow</span>
            Process Image
          </button>
        </GlassPanel>

        {/* Preview */}
        <GlassPanel className="p-6">
          <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
            <span className="material-symbols-outlined text-secondary-container">
              image
            </span>
            Preview
          </h3>

          {preview ? (
            <div className="rounded-lg overflow-hidden border border-outline-variant">
              <img
                src={preview}
                alt="Preview"
                className="w-full h-auto"
              />
            </div>
          ) : (
            <div className="border-2 border-dashed border-outline-variant rounded-lg p-12 flex flex-col items-center justify-center text-center h-96">
              <span className="material-symbols-outlined text-6xl text-on-surface-variant mb-4">
                image
              </span>
              <p className="text-body-md text-on-surface-variant">
                No image selected
              </p>
            </div>
          )}
        </GlassPanel>
      </div>

      {/* Instructions */}
      <GlassPanel className="p-6">
        <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
          <span className="material-symbols-outlined text-tertiary-container">
            lightbulb
          </span>
          Best Practices
        </h3>
        <div className="grid grid-cols-3 gap-4">
          {[
            {
              icon: 'high_quality',
              title: 'High Resolution',
              desc: 'Use high-resolution satellite imagery for better results',
            },
            {
              icon: 'wb_sunny',
              title: 'Good Lighting',
              desc: 'Ensure images have good contrast and minimal cloud cover',
            },
            {
              icon: 'crop',
              title: 'Proper Framing',
              desc: 'Focus on areas with visible road networks',
            },
          ].map((item, idx) => (
            <div key={idx} className="glass-card p-4 rounded-lg">
              <span className="material-symbols-outlined text-2xl text-primary-container mb-2 block">
                {item.icon}
              </span>
              <h4 className="text-body-md font-semibold text-on-surface mb-1">
                {item.title}
              </h4>
              <p className="text-data-sm text-on-surface-variant">
                {item.desc}
              </p>
            </div>
          ))}
        </div>
      </GlassPanel>
    </div>
  );
}
